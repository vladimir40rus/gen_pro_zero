from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc
from typing import Optional, List, Tuple, Dict, Any
from app.models.user import User
from app.models.article import Article
from app.models.follower import Follower


class ProfileRepository:
    """Репозиторий для работы с профилями пользователей"""

    def __init__(self, db: Session):
        self.db = db

    def get_profile_by_username(
            self,
            username: str,
            current_user_id: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Получение профиля пользователя по username с полной статистикой
        """
        user = self.db.query(User).filter(User.username == username).first()

        if not user:
            return None

        # Статистика
        articles_count = self.db.query(Article).filter(
            Article.author_id == user.id
        ).count()

        followers_count = self.db.query(Follower).filter(
            Follower.following_id == user.id
        ).count()

        following_count = self.db.query(Follower).filter(
            Follower.follower_id == user.id
        ).count()

        # Проверка подписки текущего пользователя
        is_following = False
        if current_user_id:
            follow = self.db.query(Follower).filter(
                Follower.follower_id == current_user_id,
                Follower.following_id == user.id
            ).first()
            is_following = follow is not None

        return {
            "user": user,
            "username": user.username,
            "bio": user.bio,
            "image_url": user.image_url,
            "following": is_following,
            "followers_count": followers_count,
            "following_count": following_count,
            "articles_count": articles_count,
            "created_at": user.created_at
        }

    def get_profile_by_id(
            self,
            user_id: int,
            current_user_id: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Получение профиля пользователя по ID с полной статистикой
        """
        user = self.db.query(User).filter(User.id == user_id).first()

        if not user:
            return None

        # Статистика
        articles_count = self.db.query(Article).filter(
            Article.author_id == user.id
        ).count()

        followers_count = self.db.query(Follower).filter(
            Follower.following_id == user.id
        ).count()

        following_count = self.db.query(Follower).filter(
            Follower.follower_id == user.id
        ).count()

        # Проверка подписки текущего пользователя
        is_following = False
        if current_user_id:
            follow = self.db.query(Follower).filter(
                Follower.follower_id == current_user_id,
                Follower.following_id == user.id
            ).first()
            is_following = follow is not None

        return {
            "user": user,
            "username": user.username,
            "bio": user.bio,
            "image_url": user.image_url,
            "following": is_following,
            "followers_count": followers_count,
            "following_count": following_count,
            "articles_count": articles_count,
            "created_at": user.created_at
        }

    def get_profile_stats(self, user_id: int) -> Dict[str, int]:
        """
        Получение только статистики профиля
        """
        articles_count = self.db.query(Article).filter(
            Article.author_id == user_id
        ).count()

        followers_count = self.db.query(Follower).filter(
            Follower.following_id == user_id
        ).count()

        following_count = self.db.query(Follower).filter(
            Follower.follower_id == user_id
        ).count()

        return {
            "articles_count": articles_count,
            "followers_count": followers_count,
            "following_count": following_count
        }

    def update_profile(
            self,
            user: User,
            bio: Optional[str] = None,
            image_url: Optional[str] = None
    ) -> User:
        """
        Обновление профиля пользователя
        """
        if bio is not None:
            user.bio = bio

        if image_url is not None:
            user.image_url = image_url

        user.updated_at = func.now()

        self.db.commit()
        self.db.refresh(user)

        return user

    def get_followers(
            self,
            user_id: int,
            current_user_id: Optional[int] = None,
            limit: int = 20,
            offset: int = 0
    ) -> Tuple[List[Dict[str, Any]], int]:
        """
        Получение списка подписчиков с деталями
        """
        query = self.db.query(User).join(
            Follower, Follower.follower_id == User.id
        ).filter(
            Follower.following_id == user_id
        ).order_by(Follower.created_at.desc())

        total = query.count()
        followers = query.offset(offset).limit(limit).all()

        result = []
        for follower in followers:
            # Проверяем, подписан ли текущий пользователь на этого подписчика
            is_following_back = False
            if current_user_id:
                follow_back = self.db.query(Follower).filter(
                    Follower.follower_id == current_user_id,
                    Follower.following_id == follower.id
                ).first()
                is_following_back = follow_back is not None

            result.append({
                "id": follower.id,
                "username": follower.username,
                "bio": follower.bio,
                "image_url": follower.image_url,
                "follows_back": is_following_back,
                "followers_count": self.db.query(Follower).filter(
                    Follower.following_id == follower.id
                ).count(),
                "following_count": self.db.query(Follower).filter(
                    Follower.follower_id == follower.id
                ).count(),
                "articles_count": self.db.query(Article).filter(
                    Article.author_id == follower.id
                ).count()
            })

        return result, total

    def get_following(
            self,
            user_id: int,
            current_user_id: Optional[int] = None,
            limit: int = 20,
            offset: int = 0
    ) -> Tuple[List[Dict[str, Any]], int]:
        """
        Получение списка подписок с деталями
        """
        query = self.db.query(User).join(
            Follower, Follower.following_id == User.id
        ).filter(
            Follower.follower_id == user_id
        ).order_by(Follower.created_at.desc())

        total = query.count()
        following = query.offset(offset).limit(limit).all()

        result = []
        for follow in following:
            # Проверяем, подписан ли текущий пользователь на этого человека
            is_following = False
            if current_user_id:
                follow_check = self.db.query(Follower).filter(
                    Follower.follower_id == current_user_id,
                    Follower.following_id == follow.id
                ).first()
                is_following = follow_check is not None

            result.append({
                "id": follow.id,
                "username": follow.username,
                "bio": follow.bio,
                "image_url": follow.image_url,
                "following": is_following,
                "followers_count": self.db.query(Follower).filter(
                    Follower.following_id == follow.id
                ).count(),
                "following_count": self.db.query(Follower).filter(
                    Follower.follower_id == follow.id
                ).count(),
                "articles_count": self.db.query(Article).filter(
                    Article.author_id == follow.id
                ).count()
            })

        return result, total

    def search_profiles(
            self,
            query: str,
            limit: int = 20,
            offset: int = 0
    ) -> Tuple[List[User], int]:
        """
        Поиск профилей по username
        """
        search_term = f"%{query}%"

        search_query = self.db.query(User).filter(
            User.username.ilike(search_term)
        ).order_by(User.username)

        total = search_query.count()
        users = search_query.offset(offset).limit(limit).all()

        return users, total