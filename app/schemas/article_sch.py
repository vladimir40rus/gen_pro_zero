from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime

# ========== СХЕМЫ ДЛЯ ПОЛУЧЕНИЯ СТАТЬИ ==========
class ProfileForArticle(BaseModel):
    """Профиль автора для статьи"""
    username: str
    bio: Optional[str] = None
    image_url: Optional[str] = None
    following: bool = False

    class Config:
        from_attributes = True

class ArticleResponseBase(BaseModel):
    """Базовая схема статьи для ответа"""
    id: int
    slug: str
    title: str
    description: str
    body: str
    author: ProfileForArticle
    tags: List[str] = []
    favorited: bool = False
    favorites_count: int = 0
    comments_count: int = 0
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ArticleResponse(BaseModel):
    """Обертка ответа со статьей"""
    article: ArticleResponseBase

class ArticlesResponse(BaseModel):
    """Обертка ответа со списком статей"""
    articles: List[ArticleResponseBase]
    articles_count: int

class ArticleFilters(BaseModel):
    """Фильтры для списка статей"""
    tag: Optional[str] = None
    author: Optional[str] = None
    favorited: Optional[str] = None
    limit: int = 20
    offset: int = 0

# ========== СХЕМЫ ДЛЯ СОЗДАНИЯ СТАТЬИ ==========
class NewArticleSchema(BaseModel):
    """Схема для создания новой статьи"""
    title: str = Field(..., min_length=3, max_length=100, example="How to Learn JavaScript in 2024")
    description: str = Field(..., min_length=10, max_length=255, example="A comprehensive guide to learning JavaScript")
    body: str = Field(..., min_length=50, example="JavaScript is one of the most popular programming languages...")
    tags: Optional[List[str]] = Field(default=[], max_length=10, example=["javascript", "programming", "webdev"])

class NewArticleRequest(BaseModel):
    """Запрос на создание статьи"""
    article: NewArticleSchema = Field(
        ..., description="Данные для создания статьи",
        escription="Данные для создания статьи",
        example={
            "title": "How to Learn JavaScript in 2024",
            "description": "A comprehensive guide to learning JavaScript",
            "body": "JavaScript is one of the most popular programming languages for web development. It allows you to create interactive and dynamic websites. In this comprehensive guide, we'll cover everything from basics to advanced concepts.",
            "tags": ["javascript", "programming", "webdev", "tutorial"]
        }
    )

# ========== СХЕМЫ ДЛЯ ОБНОВЛЕНИЯ СТАТЬИ ==========

class UpdateArticleSchema(BaseModel):
    """Схема для обновления статьи"""
    title: Optional[str] = Field(None, min_length=3, max_length=100, example="Updated Title")
    description: Optional[str] = Field(None, min_length=10, max_length=255, example="Updated description")
    body: Optional[str] = Field(None, min_length=50, example="Updated content...")

class UpdateArticleRequest(BaseModel):
    """Запрос на обновление статьи"""
    article: UpdateArticleSchema = Field(..., description="Данные для обновления")

# ========== СХЕМЫ ДЛЯ ПОИСКА ==========

class SearchParams(BaseModel):
    """Параметры поиска статей"""
    q: str = Field(..., min_length=3, description="Поисковый запрос (минимум 3 символа)", example="javascript tutorial")
    tag: Optional[str] = Field(None, description="Фильтр по тегу", example="python")
    author: Optional[str] = Field(None, description="Фильтр по автору", example="johndoe")
    limit: int = Field(20, ge=1, le=100, description="Количество записей на странице")
    offset: int = Field(0, ge=0, description="Смещение для пагинации")
    sort: str = Field("relevance", description="Сортировка: relevance, newest, oldest", example="relevance")