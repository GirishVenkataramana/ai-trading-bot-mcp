from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    # Broker
    ZERODHA_API_KEY: str = Field(default="", description="Zerodha API key")
    ZERODHA_API_SECRET: str = Field(default="", description="Zerodha API secret")
    ZERODHA_ACCESS_TOKEN: str = Field(default="", description="Zerodha access token (optional if session flow used)")
    # NIFTY 50 spot instrument token (default: 256265)
    INSTRUMENT_TOKEN: int = Field(default=256265)

    # DB / Cache
    POSTGRES_DSN: str = Field(default="postgresql+asyncpg://user:pass@localhost:5432/trading")
    REDIS_URL: str = Field(default="redis://localhost:6379/0")

    # API security
    ADMIN_API_TOKEN: str = Field(default="change-me")
    ALLOWED_IPS: str = Field(default="127.0.0.1")

    # OpenAI / LLM
    OPENAI_API_KEY: str = Field(
        default="",
        description="OpenAI API key for strategy validation - set via environment variable"
    )

    # Trading window
    TZ: str = Field(default="Asia/Kolkata")
    ACTIVE_START: str = Field(default="09:20")
    ACTIVE_END: str = Field(default="10:45")

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
