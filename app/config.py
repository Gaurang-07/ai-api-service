from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    groq_api_key: str
    gemini_api_key: str = ""
    llm_model: str = "groq/llama-3.1-8b-instant"
    redis_url: str = "redis://localhost:6379"
    database_url: str
    rate_limit: str = "10/minute"
    langfuse_public_key: str = "dummy"
    langfuse_secret_key: str = "dummy"
    langfuse_host: str = "http://localhost:3000"

    class Config:
        env_file = ".env"

settings = Settings()