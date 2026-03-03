from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    database_url: str = "sqlite:///./ml_gateway.db"

    jwt_secret: str = "change-me-in-production"
    jwt_alg: str = "HS256"
    jwt_expire_min: int = 60

    max_limit: int = 100

    env: str = "dev"


settings = Settings()
