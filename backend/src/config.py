import os
from typing import ClassVar

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    SECRET_KEY: str = Field(default=...)
    USER_ACCESS_TOKEN_NAME: str = Field(default=...)
    USER_REFRESH_TOKEN_NAME: str = Field(default=...)
    DB_NAME: str = Field(default=...)
    DB_USER: str = Field(default=...)
    DB_PASSWORD: str = Field(default="")
    DB_HOST: str = Field(default=...)
    DB_PORT: int = Field(default=...)
    S3_ENDPOINT_URL: str = Field(default=...)
    S3_ACCESS_KEY: str = Field(default=...)
    S3_SECRET_KEY: str = Field(default=...)
    S3_BUCKET_NAME: str = Field(default=...)
    S3_PUBLIC_URL: str = Field(default=...)
    RABBITMQ_URL: str = Field(default=...)

    @property
    def db_url(self) -> str:
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    model_config: ClassVar[SettingsConfigDict] = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(__file__), "..", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings: Settings = Settings()
