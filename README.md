# AI Project Management Copilot

I designed and developed this approval-first AI Project Management Copilot to help project teams review delivery status, identify risks, turn natural-language requests into proposed tasks, and prepare executive updates.

I built the application with a FastAPI backend and a responsive web dashboard. The current portfolio MVP includes:

- Project delivery metrics and rule-based risk detection for overdue and blocked work.
- An AI copilot interface with an OpenAI-compatible adapter for open-source model servers such as Ollama, vLLM, and LocalAI.
- A human-in-the-loop task proposal workflow: proposed tasks remain pending until an explicit approval or rejection.
- Jira OAuth 2.0 integration scaffolding and Jira issue creation after approval when a Jira connection is configured.
- A demo mode with synthetic project data and local approval records.
- Markdown project reports for delivery and risk reviews.

This repository contains an implemented MVP. The demo mode can be run locally; a live production deployment and a verified real Jira integration are not claimed here.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open http://localhost:8000 and API docs at /docs.

## LLM configuration

I implemented an OpenAI-compatible chat-completions adapter. Configure `LLM_BASE_URL`, `LLM_MODEL`, and optionally `LLM_API_KEY` to connect a compatible model endpoint. The adapter can work with Ollama, vLLM, or LocalAI when the endpoint is reachable by the application. If no model is configured, the application uses a rules-based fallback and identifies that fallback in its response.

## Jira integration

I implemented the Jira OAuth connection flow and issue-creation path. To configure it, set `JIRA_CLIENT_ID`, `JIRA_CLIENT_SECRET`, and `JIRA_REDIRECT_URI` using credentials from your Atlassian developer console. The callback validates OAuth state and discovers accessible Jira sites.

The current implementation is single-connection scaffolding. It still needs authenticated user accounts, encrypted token storage, refresh-token rotation, and Jira site selection before production multi-user use.

## Human approval workflow

I designed the task workflow so AI suggestions do not directly change Jira. A proposed task is stored with a pending status. Jira issue creation happens only through the explicit approval endpoint when a Jira connection is configured. In demo mode, approval is recorded locally and no external Jira system is modified.

## Railway deployment

I added Railway deployment configuration to the repository. To deploy, create a Railway project from this repository, provision PostgreSQL, and configure `DATABASE_URL`, `APP_SECRET_KEY`, LLM settings, and optional Jira credentials as Railway environment variables. Set the Jira callback URL to the deployed domain.

Deployment configuration is included, but this README does not claim that a live Railway deployment has been completed. Do not use SQLite for persistent production deployment.

## Security and project status

I built this as a portfolio MVP, not as production-hardened multi-user SaaS. Before exposing it to real users or sensitive project data, the application needs authentication, authorization, tenant isolation, encrypted OAuth tokens, CSRF protection, rate limiting, and a security review. Use synthetic data in the public demo.
