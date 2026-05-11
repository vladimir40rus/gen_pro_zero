from fastapi import APIRouter, Depends, HTTPException, status, Path
from sqlalchemy.orm import Session
from typing import Optional
from app.db.session import get_db
from app.aplication_logic.services.profile_service import ProfileService
from app.schemas.profile_sch import ProfileResponseWrapper, ProfileResponse
from app.core.get_current_user import get_current_user, get_current_user_required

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
    profile = ProfileService.get_profile(db, username, current_user_id)

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "User not found"}
        )

    return ProfileResponseWrapper(profile=ProfileResponse(**profile))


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
    try:
        profile = ProfileService.follow_user(db, current_user_id, username)

        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "User not found"}
            )

        return ProfileResponseWrapper(profile=ProfileResponse(**profile))

    except ValueError as e:
        error_msg = str(e)
        if "Cannot follow yourself" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": error_msg}
            )
        elif "Already following" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={"error": error_msg}
            )
        raise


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
    try:
        profile = ProfileService.unfollow_user(db, current_user_id, username)

        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "User not found"}
            )

        return ProfileResponseWrapper(profile=ProfileResponse(**profile))

    except ValueError as e:
        error_msg = str(e)
        if "Cannot unfollow yourself" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": error_msg}
            )
        elif "Not following" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={"error": error_msg}
            )
        raise