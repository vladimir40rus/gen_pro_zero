from typing import Optional, Dict, Any
from app.models.user import User


class FollowerService:
    """Сервис для бизнес-логики подписок"""

    @staticmethod
    def get_follow_status(
            user: User,
            current_user_id: Optional[int]
    ) -> bool:
        """
        Получение статуса подписки для пользователя
        """
        if not current_user_id or not hasattr(user, 'followers'):
            return False

        return any(
            getattr(f, 'follower_id', None) == current_user_id
            for f in user.followers
        )

    @staticmethod
    def format_profile_response(
            user: User,
            current_user_id: Optional[int],
            followers_count: int,
            following_count: int,
            articles_count: int
    ) -> Dict[str, Any]:
        """
        Форматирование профиля для ответа
        """
        return {
            "username": user.username,
            "bio": user.bio,
            "image_url": user.image_url,
            "following": FollowerService.get_follow_status(user, current_user_id),
            "followers_count": followers_count,
            "following_count": following_count,
            "articles_count": articles_count
        }

    @staticmethod
    def can_follow(follower_id: int, following_id: int) -> bool:
        """
        Проверка, может ли пользователь подписаться
        """
        if follower_id == following_id:
            return False
        return True

    @staticmethod
    def get_follow_error_message(follower_id: int, following_id: int) -> str:
        """
        Получение сообщения об ошибке при подписке
        """
        if follower_id == following_id:
            return "Cannot follow yourself"
        return "Cannot follow this user"