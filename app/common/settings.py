import os
from pydantic import PostgresDsn, ValidationError
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ASYNC_POSTGRES_DSN: PostgresDsn
    SWAGGER_URI: str = "/docs"
    TG_API_TGLABS: str
    LLM_API_KEY: str


settings = Settings(
    TG_API_TGLABS=os.getenv("TG_API_TGLABS"), LLM_API_KEY=os.getenv("LLM_API_KEY")
)
