# app/core/settings.py
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    DATABASE_URL: str
    SECRET_KEY: str
    OPENAI_KEY: str
    USERID_URL: str
    USERID_USERNAME: str
    USERID_PASSWORD: str
    DATA_API_KEY: str
    DATA_DIR: str


settings = Settings()
