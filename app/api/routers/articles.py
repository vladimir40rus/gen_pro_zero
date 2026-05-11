from fastapi import APIRouter, Depends, Query,HTTPException, status, Path
from sqlalchemy.orm import Session
from typing import Optional
from app.db.session import get_db
from app.aplication_logic.services.article_service import ArticleService
from app.schemas.article_sch import ArticlesResponse, ArticleResponseBase,ArticleResponse,NewArticleRequest,UpdateArticleRequest
from app.core.get_current_user import get_current_user  # создадим позже
from app.core.get_current_user import get_current_user_required  # для обязательной аутентификации
from app.models.user import User

router = APIRouter(prefix="/articles", tags=["Articles управление статьями"])


@router.get("", response_model=ArticlesResponse, summary="Получение списка статей")
async def get_articles(
        db: Session = Depends(get_db),
        current_user_id: Optional[int] = Depends(get_current_user),  # может быть None если не авторизован
        tag: Optional[str] = Query(None, description="Фильтр по тегу"),
        author: Optional[str] = Query(None, description="Фильтр по автору (username)"),
        favorited: Optional[str] = Query(None, description="Фильтр по избранному пользователя (username)"),
        limit: int = Query(20, ge=1, le=100, description="Количество записей на странице"),
        offset: int = Query(0, ge=0, description="Смещение для пагинации")
):
    """
    Возвращение списка статей с возможностью фильтрации
    """
    articles, total = ArticleService.get_articles(
        db=db,
        current_user_id=current_user_id,
        tag=tag,
        author=author,
        favorited=favorited,
        limit=limit,
        offset=offset
    )

    # Обогащаем статьи данными пользователя
    enriched_articles = []
    for article in articles:
        enriched = ArticleService.enrich_article_with_user_data(
            article=article,
            current_user_id=current_user_id
        )
        enriched_articles.append(ArticleResponseBase(**enriched))

    return ArticlesResponse(
        articles=enriched_articles,
        articles_count=total
    )


# ========== POST /articles - СОЗДАНИЕ СТАТЬИ ==========

@router.post("", response_model=ArticleResponse, status_code=status.HTTP_201_CREATED, summary="Создание новой статьи")
async def create_article(
        article_data: NewArticleRequest,
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)  # обязательно авторизован
):
    """Создание новой статьи"""
    # Ищем пользователя с ID=1
    # user = db.query(User).first()

    # Если нет пользователя с ID=1, берем первого попавшегося
    # if not user:
    #     user = db.query(User).first()
    """
    Создает новую статью (только для авторизованных)
    """
    # Создаем статью
    article = ArticleService.create_article(
        db=db,
        author_id=current_user_id,
        title=article_data.article.title,
        description=article_data.article.description,
        body=article_data.article.body,
        tags=article_data.article.tags
    )

    # Обогащаем статью данными пользователя
    enriched = ArticleService.enrich_article_with_user_data(
        article=article,
        current_user_id=current_user_id
    )

    return ArticleResponse(article=ArticleResponseBase(**enriched))


# ========== GET /articles/{slug} - ПОЛУЧЕНИЕ СТАТЬИ ПО SLUG ==========

@router.get("/{slug}", response_model=ArticleResponse, summary="Получение статьи по slug")
async def get_article_by_slug(
        slug: str,
        db: Session = Depends(get_db),
        current_user_id: Optional[int] = Depends(get_current_user)  # опционально
):
    """
    Возвращает полную информацию о статье
    """
    article = ArticleService.get_article_by_slug(
        db=db,
        slug=slug,
        current_user_id=current_user_id
    )

    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Article not found"}
        )

    # Обогащаем статью данными пользователя
    enriched = ArticleService.enrich_article_with_user_data(
        article=article,
        current_user_id=current_user_id
    )

    return ArticleResponse(article=ArticleResponseBase(**enriched))


# ========== PUT /articles/{slug} - ОБНОВЛЕНИЕ СТАТЬИ ==========

@router.put(
    "/{slug}",
    response_model=ArticleResponse,
    summary="Обновление статьи",
    description="Обновляет существующую статью (только автор)",
    responses={
        200: {
            "description": "Статья обновлена",
            "content": {
                "application/json": {
                    "example": {
                        "article": {
                            "id": 456,
                            "slug": "updated-title",
                            "title": "Updated Title",
                            "description": "Updated description",
                            "body": "Updated content...",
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
        403: {
            "description": "Нет прав (не автор)",
            "content": {
                "application/json": {
                    "example": {"error": "You don't have permission to edit this article"}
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
        }
    }
)
async def update_article(
        article_data: UpdateArticleRequest,
        slug: str = Path(..., description="Уникальный идентификатор статьи", example="how-to-learn-javascript-in-2024"),
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)
):
    """
    Обновление статьи

    Требует авторизации. Обновить статью может только её автор.
    """
    # Получаем статью
    article = ArticleService.get_article_by_slug(db, slug)

    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Article not found"}
        )

    # Проверяем, что текущий пользователь - автор
    if article.author_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error": "You don't have permission to edit this article"}
        )

    # Обновляем статью
    updated_article = ArticleService.update_article(
        db=db,
        article=article,
        title=article_data.article.title,
        description=article_data.article.description,
        body=article_data.article.body
    )

    # Обогащаем статью данными пользователя
    enriched = ArticleService.enrich_article_with_user_data(
        article=updated_article,
        current_user_id=current_user_id
    )

    return ArticleResponse(article=ArticleResponseBase(**enriched))


# ========== DELETE /articles/{slug} - УДАЛЕНИЕ СТАТЬИ ==========

@router.delete(
    "/{slug}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удаление статьи",
    description="Удаляет статью и все связанные данные (комментарии, лайки)",
    responses={
        204: {
            "description": "Статья удалена",
            "content": None
        },
        401: {
            "description": "Не аутентифицирован",
            "content": {
                "application/json": {
                    "example": {"error": "Authentication required"}
                }
            }
        },
        403: {
            "description": "Нет прав (не автор)",
            "content": {
                "application/json": {
                    "example": {"error": "You don't have permission to delete this article"}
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
        }
    }
)
async def delete_article(
        slug: str = Path(..., description="Уникальный идентификатор статьи", example="how-to-learn-javascript-in-2024"),
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)
):
    """
    Удаление статьи

    Требует авторизации. Удалить статью может только её автор.
    """
    # Получаем статью
    article = ArticleService.get_article_by_slug(db, slug)

    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Article not found"}
        )

    # Проверяем, что текущий пользователь - автор
    if article.author_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error": "You don't have permission to delete this article"}
        )

    # Удаляем статью
    ArticleService.delete_article(db, article)

    # Возвращаем 204 No Content (без тела ответа)
    return None


# ========== GET /search - ПОИСК СТАТЕЙ ==========

@router.get(
    "/search",
    response_model=ArticlesResponse,
    summary="Поиск статей",
    description="Полнотекстовый поиск по статьям",
    responses={
        200: {
            "description": "Результаты поиска",
            "content": {
                "application/json": {
                    "example": {
                        "articles": [
                            {
                                "id": 456,
                                "slug": "how-to-learn-javascript",
                                "title": "How to Learn JavaScript",
                                "description": "A comprehensive guide",
                                "body": "JavaScript is one of the most popular...",
                                "author": {
                                    "username": "johndoe",
                                    "bio": "Developer",
                                    "image_url": None,
                                    "following": False
                                },
                                "tags": ["javascript"],
                                "favorited": False,
                                "favorites_count": 5,
                                "comments_count": 2,
                                "created_at": "2024-02-01T14:20:00Z",
                                "updated_at": None
                            }
                        ],
                        "articles_count": 1
                    }
                }
            }
        },
        400: {
            "description": "Неверный запрос (менее 3 символов)",
            "content": {
                "application/json": {
                    "example": {"error": "Search query must be at least 3 characters long"}
                }
            }
        }
    }
)
async def search_articles(
        q: str = Query(..., min_length=3, description="Поисковый запрос (минимум 3 символа)",
                       example="javascript tutorial"),
        tag: Optional[str] = Query(None, description="Фильтр по тегу", example="python"),
        author: Optional[str] = Query(None, description="Фильтр по автору", example="johndoe"),
        limit: int = Query(20, ge=1, le=100, description="Количество записей на странице"),
        offset: int = Query(0, ge=0, description="Смещение для пагинации"),
        sort: str = Query("relevance", description="Сортировка: relevance, newest, oldest", example="relevance"),
        db: Session = Depends(get_db),
        current_user_id: Optional[int] = Depends(get_current_user)
):
    """
    Поиск статей по ключевым словам

    - **q**: поисковый запрос (обязательный, минимум 3 символа)
    - **tag**: фильтр по тегу
    - **author**: фильтр по автору
    - **sort**: relevance (по релевантности), newest (сначала новые), oldest (сначала старые)
    - **limit**: количество результатов на странице
    - **offset**: смещение для пагинации
    """
    # Проверяем длину поискового запроса
    if len(q) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "Search query must be at least 3 characters long"}
        )

    # Выполняем поиск
    articles, total = ArticleService.search_articles(
        db=db,
        query=q,
        current_user_id=current_user_id,
        tag=tag,
        author=author,
        limit=limit,
        offset=offset,
        sort=sort
    )

    # Обогащаем статьи данными пользователя
    enriched_articles = []
    for article in articles:
        enriched = ArticleService.enrich_article_with_user_data(
            article=article,
            current_user_id=current_user_id
        )
        enriched_articles.append(ArticleResponseBase(**enriched))

    return ArticlesResponse(
        articles=enriched_articles,
        articles_count=total
    )