from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from app.db.session import get_db
from app.aplication_logic.services.article_service import ArticleService
from app.schemas.article_sch import ArticlesResponse, ArticleResponseBase
from app.core.get_current_user import get_current_user, get_current_user_required

router = APIRouter(prefix="/articles", tags=["Feed персональная лента статей"])


# ========== GET /articles - ПОЛУЧЕНИЕ СПИСКА ВСЕХ СТАТЕЙ ==========

@router.get(
    "",
    response_model=ArticlesResponse,
    summary="Получение списка статей",
    description="Возвращает список всех статей с возможностью фильтрации",
    operation_id="get_all_articles"
)
async def get_all_articles(
        db: Session = Depends(get_db),
        current_user_id: Optional[int] = Depends(get_current_user),
        tag: Optional[str] = Query(None, description="Фильтр по тегу", examples={"example": {"value": "javascript"}}),
        author: Optional[str] = Query(None, description="Фильтр по автору (username)",
                                      examples={"example": {"value": "johndoe"}}),
        favorited: Optional[str] = Query(None, description="Фильтр по избранному пользователя (username)",
                                         examples={"example": {"value": "johndoe"}}),
        limit: int = Query(20, ge=1, le=100, description="Количество записей на странице"),
        offset: int = Query(0, ge=0, description="Смещение для пагинации")
):
    """
    Получение списка всех статей с фильтрацией

    - **tag**: фильтр по тегу
    - **author**: фильтр по автору
    - **favorited**: фильтр по избранному
    - **limit**: количество статей на странице
    - **offset**: смещение для пагинации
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


# ========== GET /articles/feed - ЛЕНТА СТАТЕЙ (только от подписанных авторов) ==========

@router.get(
    "/feed",
    response_model=ArticlesResponse,
    summary="Получение ленты статей",
    description="Возвращает статьи от авторов, на которых подписан пользователь",
    operation_id="get_feed"
)
async def get_feed(
        limit: int = Query(20, ge=1, le=100, description="Количество записей на странице"),
        offset: int = Query(0, ge=0, description="Смещение для пагинации"),
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)
):
    """
    Персональная лента статей

    Требует авторизации. Возвращает статьи только от авторов, на которых подписан пользователь.
    """
    articles, total = ArticleService.get_feed_articles(
        db=db,
        current_user_id=current_user_id,
        limit=limit,
        offset=offset
    )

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