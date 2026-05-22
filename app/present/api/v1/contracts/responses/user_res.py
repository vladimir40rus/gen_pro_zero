from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class UserResponse(BaseModel):
    """Ответ с данными пользователя (публичные)"""
    id: int
    username: str
    email: str
    bio: Optional[str] = None
    image_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None


class UserWithTokenResponse(UserResponse):
    """Ответ с пользователем и JWT токеном"""
    token: str = Field(..., example="eyJhbGciOiJIUzI1NiIs...")

    class Config:
        json_schema_extra = {
            "example": {
                "id": 123,
                "username": "johndoe",
                "email": "john@example.com",
                "bio": "Full-stack developer",
                "image_url": "https://storage.com/avatars/123.jpg",
                "created_at": "2024-01-15T10:30:00Z",
                "updated_at": "2024-02-20T15:45:00Z",
                "token": "fake-jwt-token-for-user-123"
            }
        }


class UserProfileResponse(BaseModel):
    """Профиль пользователя для вложенных ответов"""
    username: str
    bio: Optional[str] = None
    image_url: Optional[str] = None
    following: bool = False