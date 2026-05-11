from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, Dict, Any
from app.models.user import User
from app.models.follower import Follower
from app.models.article import Article


class ProfileService:

    @staticmethod
    def get_profile(
            db: Session,
            username: str,
            current_user_id: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Получение публичного профиля пользователя
        """
        user = db.query(User).filter(User.username == username).first()

        if not user:
            return None

        # Подсчет статистики
        articles_count = db.query(Article).filter(Article.author_id == user.id).count()
        followers_count = db.query(Follower).filter(Follower.following_id == user.id).count()
        following_count = db.query(Follower).filter(Follower.follower_id == user.id).count()

        # Проверка, подписан ли текущий пользователь
        is_following = False
        if current_user_id:
            follow = db.query(Follower).filter(
                Follower.follower_id == current_user_id,
                Follower.following_id == user.id
            ).first()
            is_following = follow is not None

        return {
            "username": user.username,
            "bio": user.bio,
            "image_url": user.image_url,
            "following": is_following,
            "followers_count": followers_count,
            "following_count": following_count,
            "articles_count": articles_count
        }

    @staticmethod
    def follow_user(
            db: Session,
            follower_id: int,
            following_username: str
    ) -> Optional[Dict[str, Any]]:
        """
        Подписка на пользователя
        """
        # Находим пользователя, на которого подписываются
        following_user = db.query(User).filter(User.username == following_username).first()

        if not following_user:
            return None

        # Нельзя подписаться на себя
        if follower_id == following_user.id:
            raise ValueError("Cannot follow yourself")

        # Проверяем, не подписан ли уже
        existing = db.query(Follower).filter(
            Follower.follower_id == follower_id,
            Follower.following_id == following_user.id
        ).first()

        if existing:
            raise ValueError("Already following this user")

        # Создаем подписку
        follow = Follower(
            follower_id=follower_id,
            following_id=following_user.id
        )

        db.add(follow)
        db.commit()

        # Возвращаем обновленный профиль
        return ProfileService.get_profile(db, following_username, follower_id)

    @staticmethod
    def unfollow_user(
            db: Session,
            follower_id: int,
            following_username: str
    ) -> Optional[Dict[str, Any]]:
        """
        Отписка от пользователя
        """
        # Находим пользователя, от которого отписываются
        following_user = db.query(User).filter(User.username == following_username).first()

        if not following_user:
            return None

        # Нельзя отписаться от себя
        if follower_id == following_user.id:
            raise ValueError("Cannot unfollow yourself")

        # Находим подписку
        follow = db.query(Follower).filter(
            Follower.follower_id == follower_id,
            Follower.following_id == following_user.id
        ).first()

        if not follow:
            raise ValueError("Not following this user")

        # Удаляем подписку
        db.delete(follow)
        db.commit()

        # Возвращаем обновленный профиль
        return ProfileService.get_profile(db, following_username, follower_id)