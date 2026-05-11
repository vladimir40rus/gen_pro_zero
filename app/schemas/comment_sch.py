from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# ========== СХЕМЫ ДЛЯ ПРОФИЛЯ АВТОРА КОММЕНТАРИЯ ==========

class ProfileForComment(BaseModel):
    """Профиль автора комментария"""
    username: str
    bio: Optional[str] = None
    image_url: Optional[str] = None
    following: bool = False
    followers_count: int = 0
    following_count: int = 0
    articles_count: int = 0

    class Config:
        from_attributes = True


# ========== СХЕМЫ ДЛЯ КОММЕНТАРИЕВ ==========

class CommentResponseBase(BaseModel):
    """Базовая схема комментария для ответа"""
    id: int
    body: str
    author: ProfileForComment
    article_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CommentResponse(BaseModel):
    """Обертка ответа с комментарием"""
    comment: CommentResponseBase


class CommentsResponse(BaseModel):
    """Обертка ответа со списком комментариев"""
    comments: List[CommentResponseBase]


# ========== СХЕМЫ ДЛЯ СОЗДАНИЯ КОММЕНТАРИЯ ==========

class NewCommentSchema(BaseModel):
    """Схема для создания нового комментария"""
    body: str = Field(..., min_length=1, max_length=1000, example="Great article! Very helpful.")


class NewCommentRequest(BaseModel):
    """Запрос на создание комментария"""
    comment: NewCommentSchema


# ========== СХЕМЫ ДЛЯ ОБНОВЛЕНИЯ КОММЕНТАРИЯ ==========

class UpdateCommentSchema(BaseModel):
    """Схема для обновления комментария"""
    body: str = Field(..., min_length=1, max_length=1000, example="Updated comment text.")


class UpdateCommentRequest(BaseModel):
    """Запрос на обновление комментария"""
    comment: UpdateCommentSchema