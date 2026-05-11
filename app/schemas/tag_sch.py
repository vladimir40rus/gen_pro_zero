from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ========== СХЕМЫ ДЛЯ ТЕГОВ ==========

class TagResponse(BaseModel):
    """Схема тега для ответа"""
    id: int
    name: str
    articles_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class TagsListResponse(BaseModel):
    """Список всех тегов"""
    tags: List[str]


class PopularTagResponse(BaseModel):
    """Популярный тег с количеством статей"""
    name: str
    count: int


class PopularTagsResponse(BaseModel):
    """Список популярных тегов"""
    tags: List[PopularTagResponse]


# ========== СХЕМЫ ДЛЯ СОЗДАНИЯ ТЕГА ==========

class NewTagRequest(BaseModel):
    """Запрос на создание тега"""
    name: str = Field(..., min_length=1, max_length=50, pattern=r'^[a-z0-9-]+$', example="javascript")