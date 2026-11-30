from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file="app/.env")

    secret_key: SecretStr
    algorithm: str = "HS256"
    access_token_expire_mins: int = 5

settings = Settings()   # pyright: ignore[reportCallIssue]
