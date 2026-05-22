from typing import Optional
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.get_current_user import get_current_user_required
from app.db.session import get_db
from app.db.repositories.article_repository import ArticleRepository
from app.models.article import Article


async def get_current_article(
        slug: str,
        db: Session = Depends(get_db)
) -> Article:
    """
    Получение текущей статьи по slug с проверкой существования.
    Используется как зависимость в эндпоинтах.
    """
    repo = ArticleRepository(db)
    article = repo.get_by_slug(slug)

    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Article not found"}
        )

    return article


async def get_current_article_with_auth(
        slug: str,
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)  # нужен импорт
) -> Article:
    """
    Получение текущей статьи с проверкой авторизации.
    """
    repo = ArticleRepository(db)
    article = repo.get_by_slug(slug)

    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Article not found"}
        )

    return article


async def get_article_by_id(
        article_id: int,
        db: Session = Depends(get_db)
) -> Article:
    """
    Получение статьи по ID.
    """
    repo = ArticleRepository(db)
    article = repo.get_by_id(article_id)

    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Article not found"}
        )

    return article