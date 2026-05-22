from pydantic import BaseModel, Field
from typing import Optional, List


class CreateArticleRequest(BaseModel):
    """Запрос на создание статьи (POST /articles)"""
    title: str = Field(..., min_length=3, max_length=100, example="How to Learn JavaScript in 2024")
    description: str = Field(..., min_length=10, max_length=255, example="A comprehensive guide to learning JavaScript")
    body: str = Field(..., min_length=50, example="JavaScript is one of the most popular programming languages...")
    tags: List[str] = Field(default_factory=list, max_length=10, example=["javascript", "programming", "webdev"])


class UpdateArticleRequest(BaseModel):
    """Запрос на обновление статьи (PUT /articles/{slug})"""
    title: Optional[str] = Field(None, min_length=3, max_length=100, example="Updated Title")
    description: Optional[str] = Field(None, min_length=10, max_length=255, example="Updated description")
    body: Optional[str] = Field(None, min_length=50, example="Updated content...")