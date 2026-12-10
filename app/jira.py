import httpx
from app.config import settings
AUTHORIZE="https://auth.atlassian.com/authorize"
async def exchange_code(code: str):
    payload={"grant_type":"authorization_code","client_id":settings.jira_client_id,"client_secret":settings.jira_client_secret,"code":code,"redirect_uri":settings.jira_redirect_uri}
    async with httpx.AsyncClient(timeout=30) as c:
        r=await c.post("https://auth.atlassian.com/oauth/token",json=payload); r.raise_for_status(); token=r.json()
        rr=await c.get("https://api.atlassian.com/oauth/token/accessible-resources",headers={"Authorization":"Bearer "+token["access_token"]}); rr.raise_for_status()
        return token,rr.json()
async def create_issue(access_token: str, cloud_id: str, fields: dict):
    url=f"https://api.atlassian.com/ex/jira/{cloud_id}/rest/api/3/issue"
    async with httpx.AsyncClient(timeout=30) as c:
        r=await c.post(url,headers={"Authorization":"Bearer "+access_token,"Accept":"application/json","Content-Type":"application/json"},json={"fields":fields}); r.raise_for_status(); return r.json()
