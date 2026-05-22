from typing import Optional
from app.domain.entities.user_dom import User
from app.domain.repositories.user_repository import UserRepository


class AuthService:
    """Доменный сервис для аутентификации"""

    def __init__(self, user_repo: UserRepository, password_verifier):
        self.user_repo = user_repo
        self.password_verifier = password_verifier

    def authenticate(self, email: str, plain_password: str) -> Optional[User]:
        """Аутентификация пользователя"""
        user = self.user_repo.get_by_email(email)

        if not user:
            return None

        if not user.verify_password(plain_password, self.password_verifier):
            return None

        return user

    @staticmethod
    def can_follow(follower_id: int, following_id: int) -> bool:
        """Может ли пользователь подписаться"""
        return follower_id != following_id