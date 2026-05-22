from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from .user import UserProfileResponse


class CommentAuthorResponse(UserProfileResponse):
    """Автор комментария с дополнительной статистикой"""
    followers_count: int = 0
    following_count: int = 0
    articles_count: int = 0


class CommentResponse(BaseModel):
    """Ответ с комментарием"""
    id: int
    body: str
    author: CommentAuthorResponse
    article_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "id": 789,
                "body": "Great article! Very helpful.",
                "author": {
                    "username": "johndoe",
                    "bio": "Full-stack developer",
                    "image_url": "https://storage.com/avatars/123.jpg",
                    "following": False,
                    "followers_count": 42,
                    "following_count": 15,
                    "articles_count": 7
                },
                "article_id": 456,
                "created_at": "2024-02-02T10:30:00Z",
                "updated_at": None
            }
        }


class CommentListResponse(BaseModel):
    """Ответ со списком комментариев"""
    comments: List[CommentResponse]