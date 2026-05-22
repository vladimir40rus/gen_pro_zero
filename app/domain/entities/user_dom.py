from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from app.domain.value_objects.email import Email


@dataclass
class User:
    """Пользователь - центральная сущность домена"""
    id: Optional[int]
    username: str
    email: Email
    password_hash: str
    bio: Optional[str] = None
    image_url: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None

    @classmethod
    def create(cls, username: str, email: str, password_hash: str) -> 'User':
        """Фабричный метод - создание нового пользователя"""
        return cls(
            id=None,
            username=username,
            email=Email(email),
            password_hash=password_hash
        )

    def update_profile(self, username: Optional[str] = None,
                       bio: Optional[str] = None,
                       image_url: Optional[str] = None) -> None:
        """Обновление профиля (бизнес-правило)"""
        if username:
            self.username = username
        if bio is not None:
            self.bio = bio
        if image_url is not None:
            self.image_url = image_url
        self.updated_at = datetime.now()

    def change_email(self, new_email: str) -> None:
        """Смена email (бизнес-правило)"""
        self.email = Email(new_email)
        self.updated_at = datetime.now()

    def verify_password(self, plain_password: str, verify_func) -> bool:
        """Проверка пароля через внешнюю функцию"""
        return verify_func(plain_password, self.password_hash)