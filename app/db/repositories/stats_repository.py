from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc
from typing import Optional, List, Tuple, Dict, Any
from datetime import datetime, date
from app.models.user import User
from app.models.article import Article
from app.models.comment import Comment
from app.models.favorite import Favorite
from app.models.follower import Follower
from app.models.tag import Tag
from app.models.tag import article_tag


class StatsRepository:
    """Репозиторий для получения статистики"""

    def __init__(self, db: Session):
        self.db = db

    def get_user_stats(self, username: str) -> Optional[Dict[str, Any]]:
        """
        Получение полной статистики пользователя
        """
        user = self.db.query(User).filter(User.username == username).first()

        if not user:
            return None

        # 1. Количество опубликованных статей
        articles_published = self.db.query(func.count(Article.id)).filter(
            Article.author_id == user.id
        ).scalar() or 0

        # 2. Общее количество просмотров всех статей пользователя
        total_views = self.db.query(func.sum(Article.views)).filter(
            Article.author_id == user.id
        ).scalar() or 0

        # 3. Количество полученных лайков (лайки на статьях пользователя)
        total_likes_received = self.db.query(func.count(Favorite.id)).join(
            Article, Favorite.article_id == Article.id
        ).filter(Article.author_id == user.id).scalar() or 0

        # 4. Количество полученных комментариев (комментарии на статьях пользователя)
        total_comments_received = self.db.query(func.count(Comment.id)).join(
            Article, Comment.article_id == Article.id
        ).filter(Article.author_id == user.id).scalar() or 0

        # 5. Количество подписчиков
        followers_count = self.db.query(func.count(Follower.id)).filter(
            Follower.following_id == user.id
        ).scalar() or 0

        # 6. Количество подписок
        following_count = self.db.query(func.count(Follower.id)).filter(
            Follower.follower_id == user.id
        ).scalar() or 0

        # 7. Дата регистрации
        joined_date = user.created_at.date()

        return {
            "username": user.username,
            "user_id": user.id,
            "email": user.email,
            "bio": user.bio,
            "image_url": user.image_url,
            "articles_published": articles_published,
            "total_views": total_views,
            "total_likes_received": total_likes_received,
            "total_comments_received": total_comments_received,
            "followers_count": followers_count,
            "following_count": following_count,
            "joined_date": joined_date,
            "created_at": user.created_at,
            "updated_at": user.updated_at
        }

    def get_article_stats(self, article_id: int) -> Dict[str, Any]:
        """
        Получение статистики по статье
        """
        article = self.db.query(Article).filter(Article.id == article_id).first()

        if not article:
            return {}

        views_count = article.views or 0
        favorites_count = self.db.query(func.count(Favorite.id)).filter(
            Favorite.article_id == article_id
        ).scalar() or 0
        comments_count = self.db.query(func.count(Comment.id)).filter(
            Comment.article_id == article_id
        ).scalar() or 0

        return {
            "article_id": article.id,
            "slug": article.slug,
            "title": article.title,
            "views_count": views_count,
            "favorites_count": favorites_count,
            "comments_count": comments_count,
            "created_at": article.created_at,
            "updated_at": article.updated_at
        }

    def get_platform_stats(self) -> Dict[str, Any]:
        """
        Получение общей статистики платформы
        """
        total_users = self.db.query(func.count(User.id)).scalar() or 0
        total_articles = self.db.query(func.count(Article.id)).scalar() or 0
        total_comments = self.db.query(func.count(Comment.id)).scalar() or 0
        total_likes = self.db.query(func.count(Favorite.id)).scalar() or 0
        total_tags = self.db.query(func.count(Tag.id)).scalar() or 0
        total_views = self.db.query(func.sum(Article.views)).scalar() or 0

        # Количество пользователей зарегистрированных сегодня
        today = datetime.now().date()
        today_start = datetime(today.year, today.month, today.day)
        new_users_today = self.db.query(func.count(User.id)).filter(
            User.created_at >= today_start
        ).scalar() or 0

        # Количество статей созданных сегодня
        new_articles_today = self.db.query(func.count(Article.id)).filter(
            Article.created_at >= today_start
        ).scalar() or 0

        return {
            "total_users": total_users,
            "total_articles": total_articles,
            "total_comments": total_comments,
            "total_likes": total_likes,
            "total_tags": total_tags,
            "total_views": total_views,
            "new_users_today": new_users_today,
            "new_articles_today": new_articles_today
        }

    def get_top_users_by_articles(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Получение топ пользователей по количеству статей
        """
        results = (
            self.db.query(
                User.id,
                User.username,
                User.bio,
                User.image_url,
                func.count(Article.id).label('articles_count')
            )
            .outerjoin(Article, Article.author_id == User.id)
            .group_by(User.id)
            .order_by(desc('articles_count'))
            .limit(limit)
            .all()
        )

        return [
            {
                "user_id": r[0],
                "username": r[1],
                "bio": r[2],
                "image_url": r[3],
                "articles_count": r[4]
            }
            for r in results
        ]

    def get_top_users_by_followers(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Получение топ пользователей по количеству подписчиков
        """
        results = (
            self.db.query(
                User.id,
                User.username,
                User.bio,
                User.image_url,
                func.count(Follower.follower_id).label('followers_count')
            )
            .outerjoin(Follower, Follower.following_id == User.id)
            .group_by(User.id)
            .order_by(desc('followers_count'))
            .limit(limit)
            .all()
        )

        return [
            {
                "user_id": r[0],
                "username": r[1],
                "bio": r[2],
                "image_url": r[3],
                "followers_count": r[4]
            }
            for r in results
        ]

    def get_top_articles_by_views(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Получение топ статей по просмотрам
        """
        articles = (
            self.db.query(Article)
            .options(
                joinedload(Article.author)
            )
            .order_by(desc(Article.views))
            .limit(limit)
            .all()
        )

        return [
            {
                "id": a.id,
                "slug": a.slug,
                "title": a.title,
                "views": a.views or 0,
                "author_username": a.author.username if a.author else None,
                "created_at": a.created_at
            }
            for a in articles
        ]

    def get_top_articles_by_likes(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Получение топ статей по лайкам
        """
        results = (
            self.db.query(
                Article.id,
                Article.slug,
                Article.title,
                Article.author_id,
                func.count(Favorite.user_id).label('likes_count')
            )
            .outerjoin(Favorite, Favorite.article_id == Article.id)
            .group_by(Article.id)
            .order_by(desc('likes_count'))
            .limit(limit)
            .all()
        )

        # Получаем авторов для статей
        result_list = []
        for r in results:
            author = self.db.query(User).filter(User.id == r[3]).first()
            result_list.append({
                "id": r[0],
                "slug": r[1],
                "title": r[2],
                "likes_count": r[4],
                "author_username": author.username if author else None,
                "created_at": None
            })

        return result_list

    def get_top_tags(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Получение топ тегов по использованию
        """
        results = (
            self.db.query(
                Tag.id,
                Tag.name,
                func.count(article_tag.c.article_id).label('usage_count')
            )
            .outerjoin(article_tag, Tag.id == article_tag.c.tag_id)
            .group_by(Tag.id)
            .order_by(desc('usage_count'))
            .limit(limit)
            .all()
        )

        return [
            {
                "id": r[0],
                "name": r[1],
                "usage_count": r[2]
            }
            for r in results
        ]

    def get_user_activity_stats(self, user_id: int, days: int = 30) -> Dict[str, Any]:
        """
        Получение активности пользователя за последние N дней
        """
        from datetime import timedelta

        start_date = datetime.now() - timedelta(days=days)

        # Статьи за период
        articles_count = self.db.query(func.count(Article.id)).filter(
            Article.author_id == user_id,
            Article.created_at >= start_date
        ).scalar() or 0

        # Комментарии за период
        comments_count = self.db.query(func.count(Comment.id)).filter(
            Comment.author_id == user_id,
            Comment.created_at >= start_date
        ).scalar() or 0

        # Лайки (добавление в избранное) за период
        likes_given = self.db.query(func.count(Favorite.id)).filter(
            Favorite.user_id == user_id,
            Favorite.created_at >= start_date
        ).scalar() or 0

        # Лайки полученные за период
        likes_received = self.db.query(func.count(Favorite.id)).join(
            Article, Favorite.article_id == Article.id
        ).filter(
            Article.author_id == user_id,
            Favorite.created_at >= start_date
        ).scalar() or 0

        return {
            "period_days": days,
            "period_start": start_date.date(),
            "articles_published": articles_count,
            "comments_written": comments_count,
            "likes_given": likes_given,
            "likes_received": likes_received
        }