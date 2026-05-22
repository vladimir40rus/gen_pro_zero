from abc import ABC, abstractmethod
from typing import Optional, List
from app.domain.entities.user import User


class UserRepository(ABC):
    """Абстракция репозитория пользователей"""

    @abstractmethod
    def save(self, user: User) -> User:
        """Сохранить пользователя"""
        pass

    @abstractmethod
    def get_by_id(self, user_id: int) -> Optional[User]:
        """Получить пользователя по ID"""
        pass

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        """Получить пользователя по email"""
        pass

    @abstractmethod
    def get_by_username(self, username: str) -> Optional[User]:
        """Получить пользователя по username"""
        pass

    @abstractmethod
    def exists_by_email(self, email: str, exclude_id: Optional[int] = None) -> bool:
        """Проверить существование email"""
        pass

    @abstractmethod
    def exists_by_username(self, username: str, exclude_id: Optional[int] = None) -> bool:
        """Проверить существование username"""
        pass