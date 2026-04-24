from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file="/Users/danishrasool/proveit/.env", env_file_encoding="utf-8")

    database_url: str
    anthropic_api_key: str
    gmail_client_id: str
    gmail_client_secret: str
    jwt_secret: str
    app_base_url: str = "http://localhost:8000"
    jwt_algorithm: str = "HS256"
    jwt_exp_minutes: int = 60 * 24


settings = Settings()
