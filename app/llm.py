import httpx
from app.config import settings

async def ask(system: str, prompt: str):
    if not settings.llm_base_url or not settings.llm_model: return None
    headers={"Authorization":f"Bearer {settings.llm_api_key}"} if settings.llm_api_key else {}
    payload={"model":settings.llm_model,"temperature":0.2,"messages":[{"role":"system","content":system},{"role":"user","content":prompt}]}
    async with httpx.AsyncClient(timeout=45) as client:
        r=await client.post(settings.llm_base_url.rstrip("/")+"/chat/completions",json=payload,headers=headers)
        r.raise_for_status(); return r.json()["choices"][0]["message"]["content"]
