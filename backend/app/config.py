from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    summarizer_service_url: str = "http://127.0.0.1:8001"
    n8n_webhook_url: str = ""
    n8n_timeout_seconds: int = 20
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
