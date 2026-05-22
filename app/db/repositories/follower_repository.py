from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc
from typing import Optional, List, Tuple
from app.models.follower import Follower
from app.models.user import User


class FollowerRepository:
    """Репозиторий для работы с подписками в БД"""

    def __init__(self, db: Session):
        self.db = db

    def follow(self, follower_id: int, following_id: int) -> Follower:
        """
        Подписка на пользователя
        """
        follow = Follower(
            follower_id=follower_id,
            following_id=following_id
        )
        self.db.add(follow)
        self.db.commit()
        self.db.refresh(follow)
        return follow

    def unfollow(self, follower_id: int, following_id: int) -> None:
        """
        Отписка от пользователя
        """
        follow = self.db.query(Follower).filter(
            Follower.follower_id == follower_id,
            Follower.following_id == following_id
        ).first()

        if follow:
            self.db.delete(follow)
            self.db.commit()

    def get_follow(self, follower_id: int, following_id: int) -> Optional[Follower]:
        """
        Получение записи о подписке
        """
        return self.db.query(Follower).filter(
            Follower.follower_id == follower_id,
            Follower.following_id == following_id
        ).first()

    def is_following(self, follower_id: int, following_id: int) -> bool:
        """
        Проверка, подписан ли пользователь
        """
        return self.get_follow(follower_id, following_id) is not None

    def get_followers(
            self,
            user_id: int,
            limit: int = 20,
            offset: int = 0
    ) -> Tuple[List[User], int]:
        """
        Получение списка подписчиков пользователя
        """
        query = self.db.query(User).options(
            joinedload(User.articles),
            joinedload(User.followers),
            joinedload(User.following)
        ).join(Follower, Follower.follower_id == User.id).filter(
            Follower.following_id == user_id
        ).order_by(Follower.created_at.desc())

        total = query.count()
        followers = query.offset(offset).limit(limit).all()

        return followers, total

    def get_following(
            self,
            user_id: int,
            limit: int = 20,
            offset: int = 0
    ) -> Tuple[List[User], int]:
        """
        Получение списка пользователей, на которых подписан пользователь
        """
        query = self.db.query(User).options(
            joinedload(User.articles),
            joinedload(User.followers),
            joinedload(User.following)
        ).join(Follower, Follower.following_id == User.id).filter(
            Follower.follower_id == user_id
        ).order_by(Follower.created_at.desc())

        total = query.count()
        following = query.offset(offset).limit(limit).all()

        return following, total

    def get_followers_count(self, user_id: int) -> int:
        """
        Получение количества подписчиков пользователя
        """
        return self.db.query(Follower).filter(
            Follower.following_id == user_id
        ).count()

    def get_following_count(self, user_id: int) -> int:
        """
        Получение количества подписок пользователя
        """
        return self.db.query(Follower).filter(
            Follower.follower_id == user_id
        ).count()

    def get_following_ids(self, user_id: int) -> List[int]:
        """
        Получение списка ID пользователей, на которых подписан пользователь
        """
        following = self.db.query(Follower.following_id).filter(
            Follower.follower_id == user_id
        ).all()

        return [f[0] for f in following]

    def get_follower_ids(self, user_id: int) -> List[int]:
        """
        Получение списка ID подписчиков пользователя
        """
        followers = self.db.query(Follower.follower_id).filter(
            Follower.following_id == user_id
        ).all()

        return [f[0] for f in followers]

    def get_mutual_followers(self, user_id: int) -> List[User]:
        """
        Получение списка взаимных подписок (кто подписан на пользователя и на кого подписан пользователь)
        """
        following_ids = set(self.get_following_ids(user_id))
        follower_ids = set(self.get_follower_ids(user_id))

        mutual_ids = following_ids.intersection(follower_ids)

        if not mutual_ids:
            return []

        users = self.db.query(User).filter(User.id.in_(mutual_ids)).all()

        return users

    def get_followers_with_details(
            self,
            user_id: int,
            current_user_id: Optional[int] = None,
            limit: int = 20,
            offset: int = 0
    ) -> Tuple[List[dict], int]:
        """
        Получение списка подписчиков с дополнительной информацией
        """
        followers, total = self.get_followers(user_id, limit, offset)

        result = []
        for follower in followers:
            result.append({
                "id": follower.id,
                "username": follower.username,
                "bio": follower.bio,
                "image_url": follower.image_url,
                "follows_back": self.is_following(follower.id, current_user_id) if current_user_id else False,
                "followers_count": self.get_followers_count(follower.id),
                "following_count": self.get_following_count(follower.id),
                "articles_count": len(follower.articles) if hasattr(follower, 'articles') else 0
            })

        return result, total

    def get_following_with_details(
            self,
            user_id: int,
            current_user_id: Optional[int] = None,
            limit: int = 20,
            offset: int = 0
    ) -> Tuple[List[dict], int]:
        """
        Получение списка подписок с дополнительной информацией
        """
        following, total = self.get_following(user_id, limit, offset)

        result = []
        for follow in following:
            result.append({
                "id": follow.id,
                "username": follow.username,
                "bio": follow.bio,
                "image_url": follow.image_url,
                "follows_back": self.is_following(follow.id, current_user_id) if current_user_id else False,
                "followers_count": self.get_followers_count(follow.id),
                "following_count": self.get_following_count(follow.id),
                "articles_count": len(follow.articles) if hasattr(follow, 'articles') else 0
            })

        return result, total

    def delete_all_user_follows(self, user_id: int) -> Tuple[int, int]:
        """
        Удаление всех подписок пользователя (и где он подписан, и на него)
        Возвращает (удалено_подписок, удалено_подписчиков)
        """
        # Удаляем подписки пользователя (на кого он подписан)
        following_deleted = self.db.query(Follower).filter(
            Follower.follower_id == user_id
        ).delete()

        # Удаляем подписчиков пользователя (кто подписан на него)
        followers_deleted = self.db.query(Follower).filter(
            Follower.following_id == user_id
        ).delete()

        self.db.commit()

        return following_deleted, followers_deleted