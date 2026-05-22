from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc
from typing import Optional, List, Tuple
from app.models.favorite import Favorite
from app.models.article import Article
from app.models.user import User


class FavoriteRepository:
    """Репозиторий для работы с избранным в БД"""

    def __init__(self, db: Session):
        self.db = db

    def add(self, user_id: int, article_id: int) -> Favorite:
        """
        Добавление статьи в избранное
        """
        favorite = Favorite(
            user_id=user_id,
            article_id=article_id
        )
        self.db.add(favorite)
        self.db.commit()
        self.db.refresh(favorite)
        return favorite

    def remove(self, user_id: int, article_id: int) -> None:
        """
        Удаление статьи из избранного
        """
        favorite = self.db.query(Favorite).filter(
            Favorite.user_id == user_id,
            Favorite.article_id == article_id
        ).first()

        if favorite:
            self.db.delete(favorite)
            self.db.commit()

    def get_by_id(self, user_id: int, article_id: int) -> Optional[Favorite]:
        """
        Получение записи избранного по user_id и article_id
        """
        return self.db.query(Favorite).filter(
            Favorite.user_id == user_id,
            Favorite.article_id == article_id
        ).first()

    def get_user_favorites(
            self,
            user_id: int,
            limit: int = 20,
            offset: int = 0
    ) -> Tuple[List[Article], int]:
        """
        Получение всех избранных статей пользователя
        """
        query = self.db.query(Article).options(
            joinedload(Article.author),
            joinedload(Article.favorites),
            joinedload(Article.comments),
            joinedload(Article.tags)
        ).join(Favorite, Favorite.article_id == Article.id).filter(
            Favorite.user_id == user_id
        ).order_by(desc(Favorite.created_at))

        total = query.count()
        articles = query.offset(offset).limit(limit).all()

        return articles, total

    def get_article_favorited_count(self, article_id: int) -> int:
        """
        Получение количества пользователей, добавивших статью в избранное
        """
        return self.db.query(Favorite).filter(
            Favorite.article_id == article_id
        ).count()

    def is_favorited(self, user_id: int, article_id: int) -> bool:
        """
        Проверка, добавил ли пользователь статью в избранное
        """
        return self.get_by_id(user_id, article_id) is not None

    def get_user_favorited_article_ids(self, user_id: int) -> List[int]:
        """
        Получение списка ID статей, которые пользователь добавил в избранное
        """
        favorites = self.db.query(Favorite.article_id).filter(
            Favorite.user_id == user_id
        ).all()

        return [f[0] for f in favorites]

    def get_most_favorited_articles(
            self,
            limit: int = 10
    ) -> List[Tuple[Article, int]]:
        """
        Получение самых популярных статей (по количеству лайков)
        """
        results = (
            self.db.query(Article, func.count(Favorite.user_id).label('favorites_count'))
            .outerjoin(Favorite, Favorite.article_id == Article.id)
            .group_by(Article.id)
            .order_by(desc('favorites_count'))
            .limit(limit)
            .all()
        )

        return results

    def delete_by_article(self, article_id: int) -> int:
        """
        Удаление всех записей избранного для статьи
        Возвращает количество удаленных записей
        """
        deleted = self.db.query(Favorite).filter(
            Favorite.article_id == article_id
        ).delete()
        self.db.commit()
        return deleted

    def delete_by_user(self, user_id: int) -> int:
        """
        Удаление всех записей избранного для пользователя
        Возвращает количество удаленных записей
        """
        deleted = self.db.query(Favorite).filter(
            Favorite.user_id == user_id
        ).delete()
        self.db.commit()
        return deleted