from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, List
from datetime import datetime, date

class UserSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=20, json_schema_extra={"example": "Джон"})
    email: EmailStr = Field(..., json_schema_extra={"example": "user@example.ru"})
    password: str = Field(..., min_length=8, max_length=20, json_schema_extra={"example": "strongpassword"})

# Для входящих данных (регистрация)
class UserRequest(BaseModel):
    user: UserSchema = Field(
        ...,
        json_schema_extra={"example": {
            "username": "johndoe",
            "email": "john@example.com",
            "password": "SecurePass123"
        }})

# контракт ответа
class UserResponseBase(BaseModel):
    id: int
    username: str
    email: str
    bio: Optional[str] = None
    image_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 123,
                "username": "johndoe",
                "email": "john@example.com",
                "bio": "Full-stack developer and tech writer",
                "image_url": "https://storage.com/avatars/123.jpg",
                "created_at": "2024-01-15T10:30:00Z",
                "updated_at": "2024-02-20T15:45:00Z"
            }
        }

    class Config:
        from_attributes = True  # Позволяет конвертировать SQLAlchemy модели
# Обертка модели для ответа
class ResponseModel(BaseModel):
    """Обертка ответа с пользователем"""
    user: UserResponseBase = Field(..., example={
        "id": 123,
        "username": "johndoe",
        "email": "john@example.com",
        "bio": "Full-stack developer and tech writer",
        "image_url": "https://storage.com/avatars/123.jpg",
        "created_at": "2024-01-15T10:30:00Z",
        "updated_at": "2024-02-20T15:45:00Z"
    })

class ValidationErrorDetail(BaseModel):
    """Кастомная ошибка валидации (как в api.yaml)"""
    errors: Dict[str, List[str]] = Field(
        ...,
        example={
            "email": ["can't be blank","is invalid"],
            "password": ["is too short (minimum is 8 characters)"]
        })

# ========== СХЕМЫ ДЛЯ ОБНОВЛЕНИЯ ПОЛЬЗОВАТЕЛЯ ==========

class UserUpdateSchema(BaseModel):
    """Схема для обновления пользователя"""
    username: Optional[str] = Field(None, min_length=3, max_length=30, example="johndoe_updated")
    email: Optional[EmailStr] = Field(None, example="john.new@example.com")
    bio: Optional[str] = Field(None, max_length=500, example="Updated bio")
    image_url: Optional[str] = Field(None, max_length=500, example="https://storage.com/avatars/123-new.jpg")


class UpdateUserRequest(BaseModel):
    """Запрос на обновление пользователя"""
    user: UserUpdateSchema = Field(
        ...,
        example={
            "username": "johndoe_updated",
            "email": "john.new@example.com",
            "bio": "Updated bio",
            "image_url": "https://storage.com/avatars/123-new.jpg"
        }
    )


# ========== СХЕМА ДЛЯ СТАТИСТИКИ ==========

class UserStatsResponse(BaseModel):
    """Статистика пользователя"""
    username: str = Field(..., example="johndoe")
    articles_published: int = Field(0, example=42, description="Количество опубликованных статей")
    total_views: int = Field(0, example=1500, description="Общее количество просмотров")
    total_likes_received: int = Field(0, example=320, description="Количество полученных лайков")
    total_comments_received: int = Field(0, example=85, description="Количество полученных комментариев")
    followers_count: int = Field(0, example=128, description="Количество подписчиков")
    following_count: int = Field(0, example=45, description="Количество подписок")
    joined_date: date = Field(..., example="2024-01-15", description="Дата регистрации")

    class Config:
        json_schema_extra = {
            "example": {
                "username": "johndoe",
                "articles_published": 42,
                "total_views": 1500,
                "total_likes_received": 320,
                "total_comments_received": 85,
                "followers_count": 128,
                "following_count": 45,
                "joined_date": "2024-01-15"
            }
        }
"""================эндпоинт регистрации пользователя с заглушкой================"""
class NewUserSchema(BaseModel):
    """Схема для регистрации нового пользователя"""
    username: str = Field(..., min_length=3, max_length=30, example="johndoe")
    email: EmailStr = Field(..., example="john@example.com")
    password: str = Field(..., min_length=8, max_length=72, example="SecurePass123")

class NewUserRequest(BaseModel):
    """Запрос на регистрацию пользователя"""
    user: NewUserSchema

class UserResponseWithToken(BaseModel):
    """Ответ с данными пользователя и токеном"""
    id: int
    username: str
    email: str
    bio: Optional[str] = None
    image_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    token: str  # JWT токен (пока заглушка)

    class Config:
        from_attributes = True

class UserResponseWrapper(BaseModel):
    """Обертка ответа с пользователем"""
    user: UserResponseWithToken

# ========== СХЕМЫ ДЛЯ АУТЕНТИФИКАЦИИ ==========

class LoginSchema(BaseModel):
    """Схема для входа"""
    email: EmailStr = Field(..., example="john@example.com")
    password: str = Field(..., min_length=8, max_length=72, example="SecurePass123")

class LoginRequest(BaseModel):
    """Запрос на аутентификацию"""
    user: LoginSchema