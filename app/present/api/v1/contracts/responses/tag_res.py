from pydantic import BaseModel
from typing import List
from datetime import datetime


class TagResponse(BaseModel):
    """Ответ с тегом"""
    id: int
    name: str
    articles_count: int = 0
    created_at: datetime


class PopularTagResponse(BaseModel):
    """Ответ с популярным тегом"""
    name: str
    count: int


class TagsListResponse(BaseModel):
    """Ответ со списком тегов"""
    tags: List[str]

    class Config:
        json_schema_extra = {
            "example": {
                "tags": ["javascript", "python", "fastapi", "sqlalchemy", "postgresql"]
            }
        }