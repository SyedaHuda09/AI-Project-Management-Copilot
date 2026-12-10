import json,secrets,time
from datetime import datetime
from urllib.parse import urlencode
from fastapi import FastAPI,Depends,HTTPException,Request
from fastapi.responses import HTMLResponse,RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field
from sqlalchemy.orm import Session
from app.config import settings
from app.db import Base,engine,get_db,SessionLocal
from app.models import Project,Approval,JiraConnection
from app.seed import seed_demo
from app.analytics import snapshot,detect_risks
from app.llm import ask
from app.jira import AUTHORIZE,exchange_code,create_issue

Base.metadata.create_all(bind=engine)
app=FastAPI(title="AI Project Management Copilot",version="0.1.0")
app.mount("/static",StaticFiles(directory="app/static"),name="static")
class ChatInput(BaseModel): project_id:int=1; question:str=Field(min_length=2,max_length=2000)
class Proposal(BaseModel): project_id:int=1; summary:str=Field(min_length=3,max_length=240); description:str=""; priority:str="Medium"; project_key:str="DEMO"
class Decision(BaseModel): note:str=""
@app.on_event("startup")
def startup():
    db=SessionLocal()
    try: seed_demo(db)
    finally: db.close()
@app.get("/health")
def health(): return {"status":"ok"}
@app.get("/",response_class=HTMLResponse)
def home():
    with open("app/static/index.html",encoding="utf-8") as f:return f.read()
@app.get("/api/projects")
def projects(db:Session=Depends(get_db)):
    return [snapshot(db,p.id) for p in db.query(Project).all()]
@app.get("/api/risks")
def risks(db:Session=Depends(get_db)):
    return [{"project":p.name,**r} for p in db.query(Project).all() for r in detect_risks(snapshot(db,p.id))]
@app.post("/api/copilot/chat")
async def chat(body:ChatInput,db:Session=Depends(get_db)):
    s=snapshot(db,body.project_id)
    if not s:raise HTTPException(404,"Project not found")
    rs=detect_risks(s)
    prompt="Project data: "+json.dumps({"project":s,"risks":rs})+"\\nQuestion: "+body.question
    try: answer=await ask("You are a project management copilot. Use only supplied facts. Label uncertainty. Never claim to have changed Jira; actions require approval.",prompt)
    except Exception as e:raise HTTPException(502,"LLM endpoint error: "+str(e)[:200])
    if not answer:answer=f'{s["name"]}: {s["completion"]}% complete; {s["overdue"]} overdue and {s["blocked"]} blocked issues. Detected risks: {len(rs)}. Configure an OpenAI-compatible open-source LLM endpoint for generated answers.'
    return {"answer":answer,"model":settings.llm_model or "rules-based fallback","risks":rs}
@app.post("/api/approvals/propose")
def propose(body:Proposal,db:Session=Depends(get_db)):
    if not db.get(Project,body.project_id):raise HTTPException(404,"Project not found")
    a=Approval(project_id=body.project_id,payload_json=body.model_dump_json(),status="pending")
    db.add(a);db.commit();db.refresh(a)
    return {"id":a.id,"status":"pending","message":"Saved for review. No Jira change has been made."}
@app.get("/api/approvals")
def list_approvals(db:Session=Depends(get_db)):
    return [{"id":a.id,"project_id":a.project_id,"payload":json.loads(a.payload_json),"status":a.status,"result":a.result} for a in db.query(Approval).order_by(Approval.id.desc()).all()]
@app.post("/api/approvals/{aid}/approve")
async def approve(aid:int,body:Decision,db:Session=Depends(get_db)):
    a=db.get(Approval,aid)
    if not a:raise HTTPException(404,"Approval not found")
    if a.status!="pending":raise HTTPException(409,"This proposal has already been decided")
    payload=json.loads(a.payload_json); conn=db.query(JiraConnection).first()
    if conn:
        fields={"project":{"key":payload["project_key"]},"summary":payload["summary"],"description":{"type":"doc","version":1,"content":[{"type":"paragraph","content":[{"type":"text","text":payload.get("description","")}]}]},"issuetype":{"name":"Task"},"priority":{"name":payload.get("priority","Medium")}}
        try: result=await create_issue(conn.access_token,conn.cloud_id,fields); a.result="Created Jira issue "+result.get("key","(key unavailable)")
        except Exception as e:raise HTTPException(502,"Jira write failed: "+str(e)[:200])
    else:a.result="Approved in demo mode; no external Jira system was changed."
    a.status="approved";a.decided_at=datetime.utcnow();db.commit()
    return {"id":a.id,"status":a.status,"result":a.result}
@app.post("/api/approvals/{aid}/reject")
def reject(aid:int,body:Decision,db:Session=Depends(get_db)):
    a=db.get(Approval,aid)
    if not a:raise HTTPException(404,"Approval not found")
    if a.status!="pending":raise HTTPException(409,"This proposal has already been decided")
    a.status="rejected";a.decided_at=datetime.utcnow();a.result=body.note[:500];db.commit()
    return {"id":a.id,"status":a.status}
@app.post("/api/reports/{pid}")
def report(pid:int,db:Session=Depends(get_db)):
    s=snapshot(db,pid)
    if not s:raise HTTPException(404,"Project not found")
    rs=detect_risks(s)
    lines=[f'# Weekly delivery report — {s["name"]}',f'- Owner: {s["owner"]}',f'- Completion: {s["completion"]}%',f'- Overdue: {s["overdue"]}',f'- Blocked: {s["blocked"]}','## Risks']
    lines += [f'- **{r["severity"]}: {r["title"]}** — {r["detail"]}. {r["recommendation"]}' for r in rs] or ['- No risks detected by current rules.']
    return {"markdown":"\\n".join(lines)}
@app.get("/auth/jira/connect")
def connect():
    if not settings.jira_client_id or not settings.jira_client_secret:raise HTTPException(400,"Set Jira OAuth client credentials first.")
    state=secrets.token_urlsafe(24);params={"audience":"api.atlassian.com","client_id":settings.jira_client_id,"scope":settings.jira_scopes,"redirect_uri":settings.jira_redirect_uri,"state":state,"response_type":"code","prompt":"consent"}
    response=RedirectResponse(AUTHORIZE+"?"+urlencode(params));response.set_cookie("jira_state",state,httponly=True,samesite="lax",secure=settings.jira_redirect_uri.startswith("https"));return response
@app.get("/auth/jira/callback")
async def callback(request:Request,code:str|None=None,state:str|None=None,error:str|None=None,db:Session=Depends(get_db)):
    if error:raise HTTPException(400,"Jira authorization failed: "+error)
    expected=request.cookies.get("jira_state")
    if not state or not expected or not secrets.compare_digest(state,expected):raise HTTPException(400,"Invalid OAuth state; restart connection.")
    if not code:raise HTTPException(400,"Missing authorization code")
    token,sites=await exchange_code(code)
    if not sites:raise HTTPException(400,"No accessible Jira sites were found.")
    site=sites[0];conn=db.query(JiraConnection).first();data={"cloud_id":site["id"],"site_name":site.get("name",""),"access_token":token["access_token"],"refresh_token":token.get("refresh_token",""),"expires_at":int(time.time())+int(token.get("expires_in",3600))}
    if conn:
        for k,v in data.items():setattr(conn,k,v)
    else:db.add(JiraConnection(**data))
    db.commit();response=RedirectResponse("/");response.delete_cookie("jira_state");return response
