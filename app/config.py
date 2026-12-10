from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_secret_key: str = "dev-only-change-me"
    database_url: str = "sqlite:///./copilot.db"
    llm_base_url: str = ""
    llm_api_key: str = ""
    llm_model: str = ""
    jira_client_id: str = ""
    jira_client_secret: str = ""
    jira_redirect_uri: str = "http://localhost:8000/auth/jira/callback"
    jira_scopes: str = "read:jira-work write:jira-work read:jira-user offline_access"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
