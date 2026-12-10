# Architecture

```text
Browser dashboard
  -> FastAPI REST API
      -> SQLAlchemy -> SQLite (local) / PostgreSQL (Railway)
      -> project analytics and deterministic risk rules
      -> OpenAI-compatible inference endpoint (open-source model)
      -> approval queue -> explicit decision -> Jira REST API
      -> Atlassian OAuth 2.0 3LO
```

The model is advisory. Proposed changes are persisted as pending approval records. The Jira write path is isolated in the approval endpoint; demo mode records the decision locally.
