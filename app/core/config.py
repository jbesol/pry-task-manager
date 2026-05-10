from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    AUTH_SERVICE_URL: str

    APP_ENV: str = "development"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()