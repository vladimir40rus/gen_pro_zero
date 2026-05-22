from fastapi import APIRouter, Depends, HTTPException, status, Path, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.db.session import get_db
from app.db.repositories import ProfileRepository, FollowerRepository
from app.core.get_current_user import get_current_user, get_current_user_required
from app.schemas.profile_sch import ProfileResponseWrapper, ProfileResponse

router = APIRouter(prefix="/profiles", tags=["Profile"])


# ========== GET /profiles/{username} - ПОЛУЧЕНИЕ ПРОФИЛЯ ==========

@router.get(
    "/{username}",
    response_model=ProfileResponseWrapper,
    summary="Получение профиля пользователя",
    description="Возвращает публичный профиль пользователя по username",
    responses={
        200: {
            "description": "Профиль найден",
            "content": {
                "application/json": {
                    "example": {
                        "profile": {
                            "username": "johndoe",
                            "bio": "Full-stack developer",
                            "image_url": "https://storage.com/avatars/123.jpg",
                            "following": False,
                            "followers_count": 42,
                            "following_count": 15,
                            "articles_count": 7
                        }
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
async def get_profile(
        username: str = Path(..., description="Имя пользователя", example="johndoe"),
        db: Session = Depends(get_db),
        current_user_id: Optional[int] = Depends(get_current_user)
):
    """
    Получение публичного профиля пользователя

    - **username**: имя пользователя
    """
    # ✅ Используем репозиторий профилей
    profile_repo = ProfileRepository(db)
    profile_data = profile_repo.get_profile_by_username(username, current_user_id)

    if not profile_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "User not found"}
        )

    profile = ProfileResponse(
        username=profile_data["username"],
        bio=profile_data["bio"],
        image_url=profile_data["image_url"],
        following=profile_data["following"],
        followers_count=profile_data["followers_count"],
        following_count=profile_data["following_count"],
        articles_count=profile_data["articles_count"]
    )

    return ProfileResponseWrapper(profile=profile)


# ========== POST /profiles/{username}/follow - ПОДПИСАТЬСЯ ==========

@router.post(
    "/{username}/follow",
    response_model=ProfileResponseWrapper,
    status_code=status.HTTP_200_OK,
    summary="Подписаться на пользователя",
    description="Добавляет подписку на указанного пользователя",
    responses={
        200: {
            "description": "Успешно подписан",
            "content": {
                "application/json": {
                    "example": {
                        "profile": {
                            "username": "johndoe",
                            "bio": "Full-stack developer",
                            "image_url": "https://storage.com/avatars/123.jpg",
                            "following": True,
                            "followers_count": 43,
                            "following_count": 15,
                            "articles_count": 7
                        }
                    }
                }
            }
        },
        400: {
            "description": "Нельзя подписаться на себя",
            "content": {
                "application/json": {
                    "example": {"error": "Cannot follow yourself"}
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
            "description": "Пользователь не найден",
            "content": {
                "application/json": {
                    "example": {"error": "User not found"}
                }
            }
        },
        409: {
            "description": "Уже подписан",
            "content": {
                "application/json": {
                    "example": {"error": "Already following this user"}
                }
            }
        }
    }
)
async def follow_user(
        username: str = Path(..., description="Имя пользователя для подписки", example="johndoe"),
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)
):
    """
    Подписка на пользователя

    Требует авторизации. Нельзя подписаться на самого себя.
    """
    profile_repo = ProfileRepository(db)
    follower_repo = FollowerRepository(db)

    # Получаем профиль пользователя, на которого подписываемся
    profile_data = profile_repo.get_profile_by_username(username, current_user_id)

    if not profile_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "User not found"}
        )

    user = profile_data["user"]

    # Нельзя подписаться на себя
    if current_user_id == user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "Cannot follow yourself"}
        )

    # Проверяем, не подписан ли уже
    if follower_repo.is_following(current_user_id, user.id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"error": "Already following this user"}
        )

    # Подписываемся
    follower_repo.follow(current_user_id, user.id)

    # Получаем обновленный профиль
    updated_profile = profile_repo.get_profile_by_username(username, current_user_id)

    profile = ProfileResponse(
        username=updated_profile["username"],
        bio=updated_profile["bio"],
        image_url=updated_profile["image_url"],
        following=updated_profile["following"],
        followers_count=updated_profile["followers_count"],
        following_count=updated_profile["following_count"],
        articles_count=updated_profile["articles_count"]
    )

    return ProfileResponseWrapper(profile=profile)


# ========== DELETE /profiles/{username}/follow - ОТПИСАТЬСЯ ==========

@router.delete(
    "/{username}/follow",
    response_model=ProfileResponseWrapper,
    status_code=status.HTTP_200_OK,
    summary="Отписаться от пользователя",
    description="Удаляет подписку на указанного пользователя",
    responses={
        200: {
            "description": "Успешно отписан",
            "content": {
                "application/json": {
                    "example": {
                        "profile": {
                            "username": "johndoe",
                            "bio": "Full-stack developer",
                            "image_url": "https://storage.com/avatars/123.jpg",
                            "following": False,
                            "followers_count": 42,
                            "following_count": 15,
                            "articles_count": 7
                        }
                    }
                }
            }
        },
        400: {
            "description": "Нельзя отписаться от себя",
            "content": {
                "application/json": {
                    "example": {"error": "Cannot unfollow yourself"}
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
            "description": "Пользователь не найден",
            "content": {
                "application/json": {
                    "example": {"error": "User not found"}
                }
            }
        },
        409: {
            "description": "Не подписан",
            "content": {
                "application/json": {
                    "example": {"error": "Not following this user"}
                }
            }
        }
    }
)
async def unfollow_user(
        username: str = Path(..., description="Имя пользователя для отписки", example="johndoe"),
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)
):
    """
    Отписка от пользователя

    Требует авторизации.
    """
    profile_repo = ProfileRepository(db)
    follower_repo = FollowerRepository(db)

    # Получаем профиль пользователя, от которого отписываемся
    profile_data = profile_repo.get_profile_by_username(username, current_user_id)

    if not profile_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "User not found"}
        )

    user = profile_data["user"]

    # Нельзя отписаться от себя
    if current_user_id == user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "Cannot unfollow yourself"}
        )

    # Проверяем, подписан ли
    if not follower_repo.is_following(current_user_id, user.id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"error": "Not following this user"}
        )

    # Отписываемся
    follower_repo.unfollow(current_user_id, user.id)

    # Получаем обновленный профиль
    updated_profile = profile_repo.get_profile_by_username(username, current_user_id)

    profile = ProfileResponse(
        username=updated_profile["username"],
        bio=updated_profile["bio"],
        image_url=updated_profile["image_url"],
        following=updated_profile["following"],
        followers_count=updated_profile["followers_count"],
        following_count=updated_profile["following_count"],
        articles_count=updated_profile["articles_count"]
    )

    return ProfileResponseWrapper(profile=profile)


# ========== GET /profiles/{username}/followers - ПОЛУЧЕНИЕ ПОДПИСЧИКОВ ==========

@router.get(
    "/{username}/followers",
    summary="Получение подписчиков пользователя",
    description="Возвращает список подписчиков пользователя"
)
async def get_followers(
        username: str = Path(..., description="Имя пользователя", example="johndoe"),
        limit: int = 20,
        offset: int = 0,
        db: Session = Depends(get_db),
        current_user_id: Optional[int] = Depends(get_current_user)
):
    """
    Получение списка подписчиков пользователя
    """
    profile_repo = ProfileRepository(db)

    # Проверяем существование пользователя
    user = profile_repo.get_profile_by_username(username)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "User not found"}
        )

    # Получаем подписчиков
    followers, total = profile_repo.get_followers(
        user_id=user["user"].id,
        current_user_id=current_user_id,
        limit=limit,
        offset=offset
    )

    return {
        "followers": followers,
        "followers_count": total
    }


# ========== GET /profiles/{username}/following - ПОЛУЧЕНИЕ ПОДПИСОК ==========

@router.get(
    "/{username}/following",
    summary="Получение подписок пользователя",
    description="Возвращает список пользователей, на которых подписан пользователь"
)
async def get_following(
        username: str = Path(..., description="Имя пользователя", example="johndoe"),
        limit: int = 20,
        offset: int = 0,
        db: Session = Depends(get_db),
        current_user_id: Optional[int] = Depends(get_current_user)
):
    """
    Получение списка подписок пользователя
    """
    profile_repo = ProfileRepository(db)

    # Проверяем существование пользователя
    user = profile_repo.get_profile_by_username(username)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "User not found"}
        )

    # Получаем подписки
    following, total = profile_repo.get_following(
        user_id=user["user"].id,
        current_user_id=current_user_id,
        limit=limit,
        offset=offset
    )

    return {
        "following": following,
        "following_count": total
    }
