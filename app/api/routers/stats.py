from fastapi import APIRouter, Depends, HTTPException, status, Path
from sqlalchemy.orm import Session
from sqlalchemy import func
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
    # Находим пользователя
    user = db.query(User).filter(User.username == username).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "User not found"}
        )

    # 1. Количество опубликованных статей
    articles_published = db.query(func.count(Article.id)).filter(
        Article.author_id == user.id
    ).scalar()

    # 2. Общее количество просмотров (если есть поле views, иначе 0)
    total_views = db.query(func.sum(Article.views)).filter(
        Article.author_id == user.id
    ).scalar() or 0

    # 3. Количество полученных лайков (лайки на статьях пользователя)
    total_likes_received = db.query(func.count(Favorite.id)).join(
        Article, Favorite.article_id == Article.id
    ).filter(Article.author_id == user.id).scalar()

    # 4. Количество полученных комментариев (комментарии на статьях пользователя)
    total_comments_received = db.query(func.count(Comment.id)).join(
        Article, Comment.article_id == Article.id
    ).filter(Article.author_id == user.id).scalar()

    # 5. Количество подписчиков
    followers_count = db.query(func.count(Follower.id)).filter(
        Follower.following_id == user.id
    ).scalar()

    # 6. Количество подписок
    following_count = db.query(func.count(Follower.id)).filter(
        Follower.follower_id == user.id
    ).scalar()

    # 7. Дата регистрации
    joined_date = user.created_at.date()

    return UserStatsResponse(
        username=user.username,
        articles_published=articles_published or 0,
        total_views=total_views,
        total_likes_received=total_likes_received or 0,
        total_comments_received=total_comments_received or 0,
        followers_count=followers_count or 0,
        following_count=following_count or 0,
        joined_date=joined_date
    )