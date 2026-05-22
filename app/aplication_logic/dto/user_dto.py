from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class UserDTO:
    """Внутренний DTO для передачи данных о пользователе между слоями"""
    id: int
    username: str
    email: str
    bio: Optional[str] = None
    image_url: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


@dataclass
class UserCreateDTO:
    """DTO для создания пользователя"""
    username: str
    email: str
    password: str


@dataclass
class UserUpdateDTO:
    """DTO для обновления пользователя"""
    username: Optional[str] = None
    email: Optional[str] = None
    bio: Optional[str] = None
    image_url: Optional[str] = None


@dataclass
class UserLoginDTO:
    """DTO для входа пользователя"""
    email: str
    password: str