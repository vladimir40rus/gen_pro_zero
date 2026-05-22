from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path

base_path = Path(__file__).parent.parent.parent / "conf"


class Settings(BaseSettings):
    title: str = Field(..., description="Title of the application")

    class Config:
        env_file = Path(base_path, ".env")
        env_file_encoding = "utf-8"

settings = Settings()