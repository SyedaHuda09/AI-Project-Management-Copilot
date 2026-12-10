# AI Project Management Copilot

An approval-first project delivery assistant. This MVP includes a FastAPI backend, responsive web dashboard, synthetic demo Jira data, an OpenAI-compatible open-source LLM adapter, Jira OAuth 2.0 scaffolding, risk detection, approvals and executive reports.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```
Open http://localhost:8000 and API docs at /docs.

## Open-source model
Set `LLM_BASE_URL`, `LLM_MODEL`, and optionally `LLM_API_KEY`. The adapter uses the OpenAI-compatible chat-completions API and can connect to Ollama, vLLM or LocalAI if reachable from the app. Without a configured model, a rules-based fallback is used and identified in the response.

## Jira OAuth
Configure `JIRA_CLIENT_ID`, `JIRA_CLIENT_SECRET`, and `JIRA_REDIRECT_URI` in your Atlassian developer console. The callback validates OAuth state and discovers accessible sites. This first version is single-connection scaffolding; production needs authenticated users, encrypted token storage, refresh-token rotation and site selection.

## Human approval
AI responses are advisory. A proposed task is stored as pending. The only Jira issue-creation path is the explicit approval endpoint. In demo mode, approval is recorded locally and no external Jira system is modified.

## Railway
Deploy from this repository, add PostgreSQL, then set `DATABASE_URL`, `APP_SECRET_KEY`, LLM settings and optional Jira credentials. Set the Jira callback URL to the deployed domain. Do not use SQLite for persistent production deployment.

## Security scope
Portfolio MVP, not production-hardened SaaS. Add authentication, authorization, tenant isolation, encrypted OAuth tokens, CSRF protection, rate limits and security review before real multi-user use. Use synthetic data in the public demo.
