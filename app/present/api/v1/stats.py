from fastapi import APIRouter, Depends, HTTPException, status, Path, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.repositories import StatsRepository
from app.db.session import get_db
from app.models.user import User
from app.models.article import Article
from app.models.comment import Comment
from app.models.favorite import Favorite
from app.models.follower import Follower
from app.schemas.user_sch import UserStatsResponse

router = APIRouter(prefix="/stats", tags=["Stats статистика пользователя"])


# ========== GET /stats/user/{username} - СТАТИСТИКА ПОЛЬЗОВАТЕЛЯ ==========

@router.get(
    "/user/{username}",
    response_model=UserStatsResponse,
    summary="Статистика пользователя",
    description="Возвращает статистику по пользователю",
    operation_id="get_user_stats",
    responses={
        200: {
            "description": "Статистика пользователя",
            "content": {
                "application/json": {
                    "example": {
                        "username": "johndoe",
                        "articles_published": 42,
                        "total_views": 1500,
                        "total_likes_received": 320,
                        "total_comments_received": 85,
                        "followers_count": 128,
                        "following_count": 45,
                        "joined_date": "2024-01-15"
                    }
                }
            }
        },
        404: {
            "description": "Пользователь не найден",
            "content": {
                "application/json": {
                    "example": {"error": "User not found"}
                }
            }
        }
    }
)
async def get_user_stats(
        username: str = Path(..., description="Имя пользователя", example="johndoe"),
        db: Session = Depends(get_db)
):
    """
    Получение статистики пользователя по username.

    - **username**: имя пользователя (например, johndoe)

    Возвращает:
    - **articles_published**: количество опубликованных статей
    - **total_views**: общее количество просмотров (TODO: добавить поле views)
    - **total_likes_received**: количество полученных лайков (лайки на статьях)
    - **total_comments_received**: количество полученных комментариев
    - **followers_count**: количество подписчиков
    - **following_count**: количество подписок
    - **joined_date**: дата регистрации
    """
    # ✅ Используем репозиторий статистики
    stats_repo = StatsRepository(db)
    stats = stats_repo.get_user_stats(username)

    if not stats:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "User not found"}
        )

    return UserStatsResponse(
        username=stats["username"],
        articles_published=stats["articles_published"],
        total_views=stats["total_views"],
        total_likes_received=stats["total_likes_received"],
        total_comments_received=stats["total_comments_received"],
        followers_count=stats["followers_count"],
        following_count=stats["following_count"],
        joined_date=stats["joined_date"]
    )


# ========== ДОПОЛНИТЕЛЬНЫЕ ЭНДПОИНТЫ ДЛЯ СТАТИСТИКИ ==========

@router.get(
    "/platform",
    summary="Общая статистика платформы",
    description="Возвращает общую статистику по всей платформе"
)
async def get_platform_stats(
        db: Session = Depends(get_db)
):
    """
    Получение общей статистики платформы
    """
    stats_repo = StatsRepository(db)
    stats = stats_repo.get_platform_stats()

    return stats


@router.get(
    "/top/users/articles",
    summary="Топ пользователей по статьям",
    description="Возвращает топ пользователей по количеству опубликованных статей"
)
async def get_top_users_by_articles(
        limit: int = Query(10, ge=1, le=50, description="Количество пользователей"),
        db: Session = Depends(get_db)
):
    """
    Получение топ пользователей по количеству статей
    """
    stats_repo = StatsRepository(db)
    top_users = stats_repo.get_top_users_by_articles(limit)

    return {"top_users": top_users}


@router.get(
    "/top/users/followers",
    summary="Топ пользователей по подписчикам",
    description="Возвращает топ пользователей по количеству подписчиков"
)
async def get_top_users_by_followers(
        limit: int = Query(10, ge=1, le=50, description="Количество пользователей"),
        db: Session = Depends(get_db)
):
    """
    Получение топ пользователей по подписчикам
    """
    stats_repo = StatsRepository(db)
    top_users = stats_repo.get_top_users_by_followers(limit)

    return {"top_users": top_users}


@router.get(
    "/top/articles/views",
    summary="Топ статей по просмотрам",
    description="Возвращает топ статей по количеству просмотров"
)
async def get_top_articles_by_views(
        limit: int = Query(10, ge=1, le=50, description="Количество статей"),
        db: Session = Depends(get_db)
):
    """
    Получение топ статей по просмотрам
    """
    stats_repo = StatsRepository(db)
    top_articles = stats_repo.get_top_articles_by_views(limit)

    return {"top_articles": top_articles}


@router.get(
    "/top/articles/likes",
    summary="Топ статей по лайкам",
    description="Возвращает топ статей по количеству лайков"
)
async def get_top_articles_by_likes(
        limit: int = Query(10, ge=1, le=50, description="Количество статей"),
        db: Session = Depends(get_db)
):
    """
    Получение топ статей по лайкам
    """
    stats_repo = StatsRepository(db)
    top_articles = stats_repo.get_top_articles_by_likes(limit)

    return {"top_articles": top_articles}


@router.get(
    "/top/tags",
    summary="Топ тегов",
    description="Возвращает топ тегов по использованию в статьях"
)
async def get_top_tags(
        limit: int = Query(10, ge=1, le=50, description="Количество тегов"),
        db: Session = Depends(get_db)
):
    """
    Получение топ тегов по использованию
    """
    stats_repo = StatsRepository(db)
    top_tags = stats_repo.get_top_tags(limit)

    return {"top_tags": top_tags}


@router.get(
    "/user/{username}/activity",
    summary="Активность пользователя",
    description="Возвращает активность пользователя за последние N дней"
)
async def get_user_activity(
        username: str = Path(..., description="Имя пользователя", example="johndoe"),
        days: int = Query(30, ge=1, le=365, description="Количество дней"),
        db: Session = Depends(get_db)
):
    """
    Получение активности пользователя
    """
    stats_repo = StatsRepository(db)

    # Сначала получаем пользователя
    user_stats = stats_repo.get_user_stats(username)

    if not user_stats:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "User not found"}
        )

    activity = stats_repo.get_user_activity_stats(user_stats["user_id"], days)

    return activity