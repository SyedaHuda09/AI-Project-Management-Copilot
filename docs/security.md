# Security limitations and production checklist

This is a portfolio MVP, not a production-hardened multi-tenant service. Before exposing it to real users:
- Add user authentication and authorization to all private endpoints, especially approval decisions.
- Encrypt OAuth access and refresh tokens with a managed KMS.
- Implement refresh-token rotation and token revocation.
- Add CSRF protection, secure session management and strict CORS.
- Add tenant isolation, rate limits, audit retention and secret redaction.
- Validate Jira project keys, issue types and priority values against the connected Jira site.
- Use PostgreSQL on Railway; SQLite is for local development only.
- Never commit .env files or confidential employer/customer data.
