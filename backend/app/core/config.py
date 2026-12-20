from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = (
        "postgresql+psycopg://roadwatch:roadwatch_dev_password@127.0.0.1:15502/roadwatch"
    )
    redis_url: str = "redis://127.0.0.1:16402/0"
    celery_broker_url: str = "redis://127.0.0.1:16402/1"
    celery_result_backend: str = "redis://127.0.0.1:16402/2"
    celery_always_eager: bool = True

    minio_endpoint: str = "127.0.0.1:19002"
    minio_access_key: str = "roadwatch_minio"
    minio_secret_key: str = "roadwatch_minio_secret"
    minio_bucket: str = "roadwatch-media"
    minio_secure: bool = False

    api_port: int = 14102
    jwt_secret: str = "roadwatch-local-dev-secret-change-in-prod"
    jwt_algorithm: str = "HS256"
    jwt_exp_minutes: int = 480
    cors_origins: str = "http://127.0.0.1:13102,http://localhost:13102"


@lru_cache
def get_settings() -> Settings:
    return Settings()
