from typing import Optional
from app.models.user import User


class UserService:
    """Сервис для бизнес-логики пользователей"""

    @staticmethod
    def create_user(repo, username: str, email: str, password: str) -> User:
        """
        Создание нового пользователя
        """
        # Проверяем, существует ли пользователь
        existing_user = repo.get_by_username_or_email(username, email)
        if existing_user:
            raise ValueError("User with this username or email already exists")

        # Создаем пользователя (пока без хеширования пароля)
        user = repo.create(
            username=username,
            email=email,
            password_hash=password  # TODO: добавить хеширование
        )

        return user

    @staticmethod
    def authenticate_user(repo, email: str, password: str) -> Optional[User]:
        """
        Аутентификация пользователя по email и паролю
        """
        user = repo.get_by_email(email)

        if not user:
            return None

        # TODO: заменить на хеширование
        if user.password_hash != password:
            return None

        return user

    @staticmethod
    def update_profile(repo, user_id: int, **kwargs) -> Optional[User]:
        """
        Обновление профиля пользователя
        """
        user = repo.get_by_id(user_id)
        if not user:
            return None

        # Проверяем уникальность username
        if 'username' in kwargs and kwargs['username']:
            if repo.exists_by_username(kwargs['username'], exclude_id=user_id):
                raise ValueError("Username already exists")

        # Проверяем уникальность email
        if 'email' in kwargs and kwargs['email']:
            if repo.exists_by_email(kwargs['email'], exclude_id=user_id):
                raise ValueError("Email already exists")

        return repo.update(user, **kwargs)

    @staticmethod
    def get_user_by_id(repo, user_id: int) -> Optional[User]:
        """Получение пользователя по ID"""
        return repo.get_by_id(user_id)

    @staticmethod
    def get_user_by_email(repo, email: str) -> Optional[User]:
        """Получение пользователя по email"""
        return repo.get_by_email(email)

    @staticmethod
    def get_user_by_username(repo, username: str) -> Optional[User]:
        """Получение пользователя по username"""
        return repo.get_by_username(username)