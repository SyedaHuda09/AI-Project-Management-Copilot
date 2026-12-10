from datetime import date
from sqlalchemy.orm import Session
from app.models import Project, Issue
DONE={"done","closed","resolved"}

def snapshot(db: Session, project_id: int):
    p=db.get(Project,project_id)
    if not p: return None
    issues=db.query(Issue).filter(Issue.project_id==project_id).all()
    done=sum(i.status.lower() in DONE for i in issues)
    overdue=[i for i in issues if i.due_date and i.due_date<date.today() and i.status.lower() not in DONE]
    blocked=[i for i in issues if i.blocked or i.status.lower()=="blocked"]
    return {"id":p.id,"name":p.name,"owner":p.owner,"target_date":p.target_date.isoformat() if p.target_date else None,"description":p.description,"total":len(issues),"done":done,"completion":round(done/len(issues)*100) if issues else 0,"overdue":len(overdue),"blocked":len(blocked),"issues":[{"key":i.key,"summary":i.summary,"status":i.status,"priority":i.priority,"assignee":i.assignee,"due_date":i.due_date.isoformat() if i.due_date else None,"blocked":i.blocked} for i in issues]}

def detect_risks(s):
    if not s:return []
    out=[]
    for i in s["issues"]:
        if i["blocked"] or i["status"].lower()=="blocked": out.append({"severity":"High","title":i["key"]+" is blocked","detail":i["summary"],"recommendation":"Confirm dependency owner and agree an unblock date."})
        if i["due_date"] and i["due_date"]<date.today().isoformat() and i["status"].lower() not in DONE: out.append({"severity":"High","title":i["key"]+" is overdue","detail":i["summary"],"recommendation":"Reconfirm scope, owner and recovery date."})
    return out
