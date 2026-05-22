from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from .user import UserProfileResponse


class AuthorResponse(UserProfileResponse):
    """Автор статьи с дополнительной статистикой"""
    followers_count: int = 0
    following_count: int = 0
    articles_count: int = 0


class ArticleResponse(BaseModel):
    """Ответ со статьей"""
    id: int
    slug: str
    title: str
    description: str
    body: str
    author: AuthorResponse
    tags: List[str] = []
    favorited: bool = False
    favorites_count: int = 0
    comments_count: int = 0
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "id": 456,
                "slug": "how-to-learn-javascript-in-2024",
                "title": "How to Learn JavaScript in 2024",
                "description": "A comprehensive guide to learning JavaScript",
                "body": "JavaScript is one of the most popular programming languages...",
                "author": {
                    "username": "johndoe",
                    "bio": "Full-stack developer",
                    "image_url": "https://storage.com/avatars/123.jpg",
                    "following": True,
                    "followers_count": 42,
                    "following_count": 15,
                    "articles_count": 7
                },
                "tags": ["javascript"],
                "favorited": True,
                "favorites_count": 42,
                "comments_count": 15,
                "created_at": "2024-02-01T14:20:00Z",
                "updated_at": "2024-02-05T09:15:00Z"
            }
        }


class ArticleListResponse(BaseModel):
    """Ответ со списком статей"""
    articles: List[ArticleResponse]
    articles_count: int