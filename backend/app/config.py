from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    llm_gateway_url: str = ""
    llm_gateway_api_key: str = ""
    llm_gateway_model: str = "job-agent-fast"
    geekflare_api_key: str = ""
    database_url: str = "sqlite+aiosqlite:///./job_agent.db"
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    class Config:
        env_file = ".env"

settings = Settings()
