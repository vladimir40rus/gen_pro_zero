from typing import Optional
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.repositories.favorite_repository import FavoriteRepository
from app.db.repositories.article_repository import ArticleRepository
from app.core.get_current_user import get_current_user_required
from app.models.favorite import Favorite


async def get_current_favorite(
        article_id: int,
        user_id: int,
        db: Session = Depends(get_db)
) -> Favorite:
    """
    Получение записи избранного по user_id и article_id.
    Используется как зависимость в эндпоинтах.
    """
    repo = FavoriteRepository(db)
    favorite = repo.get_by_id(user_id, article_id)

    if not favorite:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Article not in favorites"}
        )

    return favorite


async def check_article_exists(
        article_id: int,
        db: Session = Depends(get_db)
) -> int:
    """
    Проверка существования статьи.
    Возвращает article_id, если статья существует.
    """
    repo = ArticleRepository(db)
    article = repo.get_by_id(article_id)

    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Article not found"}
        )

    return article_id