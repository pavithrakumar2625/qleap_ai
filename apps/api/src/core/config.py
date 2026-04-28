from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_ENV = Path(__file__).resolve().parents[4] / ".env"


class Settings(BaseSettings):
    app_name: str = "QLEAP"
    env: str = "development"
    api_port: int = 9010
    web_origin: str = "http://127.0.0.1:4300"
    web_origins: List[str] = [
        "http://127.0.0.1:4300",
        "http://127.0.0.1:4301",
        "http://127.0.0.1:4302",
        "http://localhost:4300",
        "http://localhost:4301",
        "http://localhost:4302",
    ]
    jwt_secret: str = "change-me"
    jwt_expiry_hours: int = 8
    admin_name: str = "QLEAP Administrator"
    admin_email: str = "admin@qleap.local"
    admin_password: str = "ChangeThisAdminPassword!"
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    database_url: str = "postgresql+psycopg://postgres:Pavi2625@localhost:5432/qleap"
    trusted_hosts: List[str] = ["127.0.0.1", "localhost", "testserver"]
    gzip_minimum_size: int = 1024

    model_config = SettingsConfigDict(
        env_prefix="QLEAP_",
        env_file=str(ROOT_ENV),
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()

if settings.env.lower() == "production":
    if settings.jwt_secret == "change-me":
        raise RuntimeError("QLEAP_JWT_SECRET must be set to a strong secret in production.")
    if settings.admin_password == "ChangeThisAdminPassword!":
        raise RuntimeError("QLEAP_ADMIN_PASSWORD must be changed in production.")
