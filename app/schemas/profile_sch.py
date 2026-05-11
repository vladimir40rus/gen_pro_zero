from pydantic import BaseModel, Field
from typing import Optional


# ========== СХЕМЫ ДЛЯ ПРОФИЛЯ ==========

class ProfileResponse(BaseModel):
    """Публичный профиль пользователя"""
    username: str = Field(..., example="johndoe")
    bio: Optional[str] = Field(None, example="Full-stack developer")
    image_url: Optional[str] = Field(None, example="https://storage.com/avatars/123.jpg")
    following: bool = Field(False, description="Подписан ли текущий пользователь")
    followers_count: int = Field(0, example=42)
    following_count: int = Field(0, example=15)
    articles_count: int = Field(0, example=7)

    class Config:
        from_attributes = True


class ProfileResponseWrapper(BaseModel):
    """Обертка ответа с профилем"""
    profile: ProfileResponse


class FollowResponse(BaseModel):
    """Ответ при подписке/отписке"""
    profile: ProfileResponse