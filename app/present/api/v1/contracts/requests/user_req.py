from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class RegisterUserRequest(BaseModel):
    """Запрос на регистрацию пользователя (POST /users)"""
    username: str = Field(..., min_length=3, max_length=30, example="johndoe")
    email: EmailStr = Field(..., example="john@example.com")
    password: str = Field(..., min_length=8, max_length=72, example="SecurePass123")


class LoginUserRequest(BaseModel):
    """Запрос на аутентификацию (POST /users/login)"""
    email: EmailStr = Field(..., example="john@example.com")
    password: str = Field(..., min_length=8, max_length=72, example="SecurePass123")


class UpdateUserRequest(BaseModel):
    """Запрос на обновление профиля (PUT /user)"""
    username: Optional[str] = Field(None, min_length=3, max_length=30, example="johndoe_updated")
    email: Optional[EmailStr] = Field(None, example="john.new@example.com")
    bio: Optional[str] = Field(None, max_length=500, example="Updated bio")
    image_url: Optional[str] = Field(None, max_length=500, example="https://storage.com/avatars/123-new.jpg")