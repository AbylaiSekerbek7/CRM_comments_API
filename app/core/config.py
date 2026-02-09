from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, extra="ignore")

    APP_NAME: str = "CRM Comments API"
    ENVIRONMENT: str = "dev"
    API_V1_PREFIX: str = "/api/v1"

    JWT_SECRET_KEY: str = "CHANGE_ME_PLEASE"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/crm_comments"

settings = Settings()
