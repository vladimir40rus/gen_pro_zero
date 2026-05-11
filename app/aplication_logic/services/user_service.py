from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from app.models.user import User


class UserService:

    @staticmethod
    def create_user(
            db: Session,
            username: str,
            email: str,
            password: str
    ) -> User:
        """
        Создание нового пользователя
        """
        # Проверяем, существует ли пользователь с таким username или email
        existing_user = db.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()

        if existing_user:
            raise ValueError("User with this username or email already exists")

        # Создаем пользователя (пока без хеширования пароля)
        user = User(
            username=username,
            email=email,
            password_hash=password,  # временно храним как есть (потом добавим хеширование)
            created_at=func.now()
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        return user

    @staticmethod
    def authenticate_user(
            db: Session,
            email: str,
            password: str
    ) -> Optional[User]:
        """
        Аутентификация пользователя по email и паролю
        """
        # Ищем пользователя по email
        user = db.query(User).filter(User.email == email).first()

        # Проверяем существование пользователя и пароль
        if not user:
            return None

        # Временно: прямое сравнение паролей (потом заменим на хеширование)
        if user.password_hash != password:
            return None

        return user

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """Получение пользователя по ID"""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Получение пользователя по email"""
        return db.query(User).filter(User.email == email).first()