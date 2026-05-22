from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from app.models.user import User


class UserRepository:
    """Репозиторий для работы с пользователями в БД"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, username: str, email: str, password_hash: str) -> User:
        """Создание нового пользователя"""
        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            created_at=func.now()
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def get_by_id(self, user_id: int) -> Optional[User]:
        """Получение пользователя по ID"""
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_email(self, email: str) -> Optional[User]:
        """Получение пользователя по email"""
        return self.db.query(User).filter(User.email == email).first()

    def get_by_username(self, username: str) -> Optional[User]:
        """Получение пользователя по username"""
        return self.db.query(User).filter(User.username == username).first()

    def get_by_username_or_email(self, username: str, email: str) -> Optional[User]:
        """Проверка существования пользователя по username или email"""
        return self.db.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()

    def update(self, user: User, **kwargs) -> User:
        """Обновление пользователя"""
        for key, value in kwargs.items():
            if hasattr(user, key) and value is not None:
                setattr(user, key, value)

        user.updated_at = func.now()
        self.db.commit()
        self.db.refresh(user)
        return user

    def update_password(self, user: User, new_password_hash: str) -> User:
        """Обновление пароля пользователя"""
        user.password_hash = new_password_hash
        user.updated_at = func.now()
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete(self, user: User) -> None:
        """Удаление пользователя"""
        self.db.delete(user)
        self.db.commit()

    def exists_by_username(self, username: str, exclude_id: Optional[int] = None) -> bool:
        """Проверка существования username"""
        query = self.db.query(User).filter(User.username == username)
        if exclude_id:
            query = query.filter(User.id != exclude_id)
        return query.first() is not None

    def exists_by_email(self, email: str, exclude_id: Optional[int] = None) -> bool:
        """Проверка существования email"""
        query = self.db.query(User).filter(User.email == email)
        if exclude_id:
            query = query.filter(User.id != exclude_id)
        return query.first() is not None