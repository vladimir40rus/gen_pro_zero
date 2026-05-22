from fastapi import APIRouter, Depends, HTTPException, status, Path
from sqlalchemy.orm import Session

from app.db.repositories import FavoriteRepository, ArticleRepository
from app.db.session import get_db
from app.aplication_logic.services.favorite_service import FavoriteService
from app.aplication_logic.services.article_service import ArticleService
from app.schemas.article_sch import ArticleResponse, ArticleResponseBase
from app.core.get_current_user import get_current_user_required
from app.models.article import Article

router = APIRouter(prefix="/articles/{slug}/favorite", tags=["Favorites избранное (лайки)"])


# ========== POST /articles/{slug}/favorite - ДОБАВИТЬ В ИЗБРАННОЕ ==========

@router.post(
    "",
    response_model=ArticleResponse,
    status_code=status.HTTP_200_OK,
    summary="Добавить в избранное",
    description="Добавляет статью в избранное пользователя",
    responses={
        200: {
            "description": "Статья добавлена в избранное",
            "content": {
                "application/json": {
                    "example": {
                        "article": {
                            "id": 456,
                            "slug": "how-to-learn-javascript-in-2024",
                            "title": "How to Learn JavaScript in 2024",
                            "description": "A comprehensive guide",
                            "body": "JavaScript is one of the most popular programming languages...",
                            "author": {
                                "username": "johndoe",
                                "bio": "Full-stack developer",
                                "image_url": "https://storage.com/avatars/123.jpg",
                                "following": False,
                                "followers_count": 42,
                                "following_count": 15,
                                "articles_count": 7
                            },
                            "tags": ["javascript"],
                            "favorited": True,
                            "favorites_count": 43,
                            "comments_count": 15,
                            "created_at": "2024-02-01T14:20:00Z",
                            "updated_at": "2024-02-05T09:15:00Z"
                        }
                    }
                }
            }
        },
        401: {
            "description": "Не аутентифицирован",
            "content": {
                "application/json": {
                    "example": {"error": "Authentication required"}
                }
            }
        },
        404: {
            "description": "Статья не найдена",
            "content": {
                "application/json": {
                    "example": {"error": "Article not found"}
                }
            }
        },
        409: {
            "description": "Статья уже в избранном",
            "content": {
                "application/json": {
                    "example": {"error": "Article already in favorites"}
                }
            }
        }
    }
)
async def favorite_article(
        slug: str = Path(..., description="Уникальный идентификатор статьи",
                         examples={"example": {"value": "how-to-learn-javascript-in-2024"}}),
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)
):
    """
    Добавление статьи в избранное

    Требует авторизации. Добавляет статью в избранное текущего пользователя.
    """
    # Находим статью по slug
    article_repo = ArticleRepository(db)
    article = article_repo.get_by_slug(slug)

    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Article not found"}
        )

    # Проверяем, не добавлена ли уже статья в избранное
    fav_repo = FavoriteRepository(db)
    if fav_repo.is_favorited(current_user_id, article.id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"error": "Article already in favorites"}
        )

    # Добавляем в избранное
    fav_repo.add(current_user_id, article.id)

    # Получаем обновленное количество лайков
    favorites_count = fav_repo.get_article_favorited_count(article.id)

    # Обогащаем статью данными пользователя
    enriched = ArticleService.enrich_article_with_user_data(
        article=article,
        current_user_id=current_user_id
    )

    # Обновляем статус избранного
    enriched['favorited'] = True
    enriched['favorites_count'] = favorites_count

    return ArticleResponse(article=ArticleResponseBase(**enriched))


# ========== DELETE /articles/{slug}/favorite - УДАЛИТЬ ИЗ ИЗБРАННОГО ==========

@router.delete(
    "",
    response_model=ArticleResponse,
    status_code=status.HTTP_200_OK,
    summary="Удалить из избранного",
    description="Удаляет статью из избранного пользователя",
    responses={
        200: {
            "description": "Статья удалена из избранного",
            "content": {
                "application/json": {
                    "example": {
                        "article": {
                            "id": 456,
                            "slug": "how-to-learn-javascript-in-2024",
                            "title": "How to Learn JavaScript in 2024",
                            "description": "A comprehensive guide",
                            "body": "JavaScript is one of the most popular programming languages...",
                            "author": {
                                "username": "johndoe",
                                "bio": "Full-stack developer",
                                "image_url": "https://storage.com/avatars/123.jpg",
                                "following": False,
                                "followers_count": 42,
                                "following_count": 15,
                                "articles_count": 7
                            },
                            "tags": ["javascript"],
                            "favorited": False,
                            "favorites_count": 42,
                            "comments_count": 15,
                            "created_at": "2024-02-01T14:20:00Z",
                            "updated_at": "2024-02-05T09:15:00Z"
                        }
                    }
                }
            }
        },
        401: {
            "description": "Не аутентифицирован",
            "content": {
                "application/json": {
                    "example": {"error": "Authentication required"}
                }
            }
        },
        404: {
            "description": "Статья не найдена",
            "content": {
                "application/json": {
                    "example": {"error": "Article not found"}
                }
            }
        },
        409: {
            "description": "Статья не в избранном",
            "content": {
                "application/json": {
                    "example": {"error": "Article not in favorites"}
                }
            }
        }
    }
)
async def unfavorite_article(
        slug: str = Path(..., description="Уникальный идентификатор статьи",
                         examples={"example": {"value": "how-to-learn-javascript-in-2024"}}),
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)
):
    """
    Удаление статьи из избранного

    Требует авторизации. Удаляет статью из избранного текущего пользователя.
    """
    # Находим статью по slug
    article_repo = ArticleRepository(db)
    article = article_repo.get_by_slug(slug)

    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Article not found"}
        )

    # Проверяем, есть ли статья в избранном
    fav_repo = FavoriteRepository(db)
    if not fav_repo.is_favorited(current_user_id, article.id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"error": "Article not in favorites"}
        )

    # Удаляем из избранного
    fav_repo.remove(current_user_id, article.id)

    # Получаем обновленное количество лайков
    favorites_count = fav_repo.get_article_favorited_count(article.id)

    # Обогащаем статью данными пользователя
    enriched = ArticleService.enrich_article_with_user_data(
        article=article,
        current_user_id=current_user_id
    )

    # Обновляем статус избранного
    enriched['favorited'] = False
    enriched['favorites_count'] = favorites_count

    return ArticleResponse(article=ArticleResponseBase(**enriched))