from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from app.models.favorite import Favorite
from app.models.article import Article
from app.models.user import User


class FavoriteService:

    @staticmethod
    def add_to_favorites(
            db: Session,
            user_id: int,
            article_id: int
    ) -> dict:
        """
        Добавление статьи в избранное
        """
        # Проверяем, существует ли статья
        article = db.query(Article).filter(Article.id == article_id).first()
        if not article:
            raise ValueError("Article not found")

        # Проверяем, не добавлена ли уже статья в избранное
        existing = db.query(Favorite).filter(
            Favorite.user_id == user_id,
            Favorite.article_id == article_id
        ).first()

        if existing:
            raise ValueError("Article already in favorites")

        # Добавляем в избранное
        favorite = Favorite(
            user_id=user_id,
            article_id=article_id
        )

        db.add(favorite)
        db.commit()
        db.refresh(favorite)

        return {
            "article_id": article_id,
            "favorited": True,
            "favorites_count": db.query(Favorite).filter(Favorite.article_id == article_id).count()
        }

    @staticmethod
    def remove_from_favorites(
            db: Session,
            user_id: int,
            article_id: int
    ) -> dict:
        """
        Удаление статьи из избранного
        """
        # Проверяем, существует ли статья
        article = db.query(Article).filter(Article.id == article_id).first()
        if not article:
            raise ValueError("Article not found")

        # Находим запись в избранном
        favorite = db.query(Favorite).filter(
            Favorite.user_id == user_id,
            Favorite.article_id == article_id
        ).first()

        if not favorite:
            raise ValueError("Article not in favorites")

        # Удаляем из избранного
        db.delete(favorite)
        db.commit()

        return {
            "article_id": article_id,
            "favorited": False,
            "favorites_count": db.query(Favorite).filter(Favorite.article_id == article_id).count()
        }

    @staticmethod
    def check_favorited(
            db: Session,
            user_id: int,
            article_id: int
    ) -> bool:
        """
        Проверка, добавлена ли статья в избранное
        """
        favorite = db.query(Favorite).filter(
            Favorite.user_id == user_id,
            Favorite.article_id == article_id
        ).first()

        return favorite is not None