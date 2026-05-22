from pydantic import BaseModel
from typing import Optional


class ProfileResponse(BaseModel):
    """Ответ с профилем пользователя"""
    username: str
    bio: Optional[str] = None
    image_url: Optional[str] = None
    following: bool = False
    followers_count: int = 0
    following_count: int = 0
    articles_count: int = 0

    class Config:
        json_schema_extra = {
            "example": {
                "username": "johndoe",
                "bio": "Full-stack developer",
                "image_url": "https://storage.com/avatars/123.jpg",
                "following": False,
                "followers_count": 42,
                "following_count": 15,
                "articles_count": 7
            }
        }