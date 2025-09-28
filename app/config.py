# app/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # SMTP
    SMTP_GMAIL_ADDRESS: str
    SMTP_GMAIL_APP_PASSWORD: str
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587

    # OIDC (optional if you run without Keycloak)
    OIDC_ISSUER_URL: str | None = None
    OIDC_CLIENT_ID: str | None = None
    OIDC_CLIENT_SECRET: str | None = None

    # App
    TOKEN_SECRET: str = "change-me"
    MAX_UPLOAD_MB: int = 10
    RETENTION_DAYS: int = 10
    PUBLIC_URL: str = "http://localhost:8000"

    # Crypto (optional)
    PFX_PATH: str | None = None
    PFX_PASSWORD: str | None = None

    # Mediation mode default
    MEDIATION_MODE: str = "mediated_by_gmail"

    # Database URL for runtime components that read from env
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/signerdb"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

settings = Settings()
