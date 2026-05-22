from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, EmailStr, Field
from app.db.session import session_maker
from app.schemas import user_sch
from sqlalchemy import select, func
from app.models.user import User
from app.models.article import Article
from app.models.comment import Comment
from app.models.favorite import Favorite
from app.models.follower import Follower
from sqlalchemy.orm import Session
from app.aplication_logic.services.user_service import UserService
from app.schemas.user_sch import NewUserRequest, UserResponseWrapper, UserResponseWithToken, LoginRequest
from app.db.session import get_db
from app.db.repositories import UserRepository

router = APIRouter()

# @router.post("users/login",tags=["Authentication регистрация и аутентификация"], response_model=UserResponseWrapper, summary="Аутентификация пользователя")
#
# async def login_user(
#         login_data: LoginRequest,
#         db: Session = Depends(get_db)
# ):
@router.post("/users/login", tags=["Authentication регистрация и аутентификация"], response_model=UserResponseWrapper)
async def login_user(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """Проверяет credentials и возвращает JWT токен"""
    # ✅ Используем репозиторий
    repo = UserRepository(db)

    user = UserService.authenticate_user(
        repo=repo,  # передаем репозиторий вместо db
        email=login_data.user.email,
        password=login_data.user.password
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"errors": {"email or password": ["is invalid"]}}
        )

    response = UserResponseWithToken(
        id=user.id,
        username=user.username,
        email=user.email,
        bio=user.bio,
        image_url=user.image_url,
        created_at=user.created_at,
        updated_at=user.updated_at,
        token=f"fake-jwt-token-for-user-{user.id}"
    )

    return UserResponseWrapper(user=response)

# ========== POST /users - РЕГИСТРАЦИЯ (с двумя тегами) ==========
@router.post(
    "/users",
    tags=["Authentication регистрация и аутентификация", "Users управление пользователями и профилями"],
    response_model=user_sch.ResponseModel,
    status_code=status.HTTP_201_CREATED,
    summary="Регистрация нового пользователя",
    description="Создает нового пользователя и возвращает данные пользователя",
    responses={
        422: {
            "description": "Ошибка валидации (email или username уже заняты)",
            "model": user_sch.ValidationErrorDetail,
            "content": {
                "application/json": {
                    "example": {
                        "errors": {
                            "email": ["can't be blank","is invalid"],
                            "password": ["is too short (minimum is 8 characters)"]
                        }
                    }
                }
            }
        }
    }
)
def create_user(request: user_sch.UserRequest, db: Session = Depends(get_db)):
    """Создать нового пользователя"""
    # ✅ Используем репозиторий
    repo = UserRepository(db)

    # Проверяем существование пользователя
    existing_user = repo.get_by_username_or_email(
        request.user.username,
        request.user.email
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already exists"
        )

    # Создаем пользователя через сервис
    user = UserService.create_user(
        repo=repo,
        username=request.user.username,
        email=request.user.email,
        password=request.user.password
    )

    # Преобразуем в ResponseModel
    user_response = user_sch.UserResponseBase(
        id=user.id,
        username=user.username,
        email=user.email,
        bio=user.bio,
        image_url=user.image_url,
        created_at=user.created_at,
        updated_at=user.updated_at
    )

    return user_sch.ResponseModel(user=user_response)

# ========== GET /user ==========
@router.get("/user",
            tags=["Users управление пользователями и профилями"],
            description="Возвращает информацию о текущем аутентифицированном пользователе",
            summary="Получение текущего пользователя",
            status_code=status.HTTP_200_OK,
            response_model=user_sch.ResponseModel)
def get_users(db: Session = Depends(get_db)):
    """Получение текущего пользователя (временно возвращает первого)"""
    # ✅ Используем репозиторий
    repo = UserRepository(db)
    user = repo.get_by_id(1)  # временно ID=1

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "User not found"}
        )

    user_response = user_sch.UserResponseBase(
        id=user.id,
        username=user.username,
        email=user.email,
        bio=user.bio,
        image_url=user.image_url,
        created_at=user.created_at,
        updated_at=user.updated_at
    )
    return user_sch.ResponseModel(user=user_response)


class UnauthorizedError(BaseModel):
    error: str = Field(..., example="Authentication required")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Authentication required"
            }
        }


# ========== PUT /user - ОБНОВЛЕНИЕ ПОЛЬЗОВАТЕЛЯ ==========
@router.put(
    "/user",
    tags=["Users управление пользователями и профилями"],
    response_model=user_sch.ResponseModel,
    status_code=status.HTTP_200_OK,
    summary="Обновление профиля",
    description="Обновляет информацию о текущем пользователе",
    responses={
        200: {
            "description": "Профиль обновлен",
            "content": {
                "application/json": {
                    "example": {
                        "user": {
                            "id": 123,
                            "username": "johndoe_updated",
                            "email": "john.new@example.com",
                            "bio": "Updated bio",
                            "image_url": "https://storage.com/avatars/123-new.jpg",
                            "created_at": "2024-01-15T10:30:00Z",
                            "updated_at": "2024-02-20T15:45:00Z"
                        }
                    }
                }
            }
        },
        401: {
            "description": "Не аутентифицирован",
            "content": {
                "application/json": {
                    "example": {
                        "error": "Authentication required"
                    }
                }
            }
        },
        422: {
            "description": "Ошибка валидации",
            "content": {
                "application/json": {
                    "example": {
                        "errors": {
                            "email": ["can't be blank","is invalid"],
                            "password": ["is too short (minimum is 8 characters)"]
                        }
                    }
                }
            }
        }
    }
)
def update_user(
        request: user_sch.UpdateUserRequest,
        db: Session = Depends(get_db)
):
    """Обновить профиль текущего пользователя"""
    # ✅ Используем репозиторий и сервис
    repo = UserRepository(db)

    # Временно получаем первого пользователя
    user = repo.get_by_id(1)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "User not found"}
        )

    update_data = request.user
    update_fields = {}

    if update_data.username is not None:
        update_fields['username'] = update_data.username
    if update_data.email is not None:
        update_fields['email'] = update_data.email
    if update_data.bio is not None:
        update_fields['bio'] = update_data.bio
    if update_data.image_url is not None:
        update_fields['image_url'] = update_data.image_url

    try:
        updated_user = UserService.update_profile(
            repo=repo,
            user_id=user.id,
            **update_fields
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"errors": {"username or email": [str(e)]}}
        )

    user_response = user_sch.UserResponseBase(
        id=updated_user.id,
        username=updated_user.username,
        email=updated_user.email,
        bio=updated_user.bio,
        image_url=updated_user.image_url,
        created_at=updated_user.created_at,
        updated_at=updated_user.updated_at
    )

    return user_sch.ResponseModel(user=user_response)


# ========== СТАТИСТИКА ПОЛЬЗОВАТЕЛЯ ==========
@router.get(
    "/stats/user/{username}",
    tags=["Users управление пользователями и профилями"],
    summary="Статистика пользователя",
    description="Возвращает статистику по пользователю",
    status_code=status.HTTP_200_OK,
    response_model=user_sch.UserStatsResponse,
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
                    "example": {
                        "error": "User not found"
                    }
                }
            }
        }
    }
)
def get_user_stats(username: str, db: Session = Depends(get_db)):
    """Получить статистику пользователя по username"""
    repo = UserRepository(db)
    user = repo.get_by_username(username)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "User not found"}
        )

    # 1. Количество опубликованных статей
    articles_published = db.query(func.count(Article.id)).filter(
        Article.author_id == user.id
    ).scalar()

    # 2. Общее количество просмотров
    total_views = 0

    # 3. Количество полученных лайков
    total_likes_received = db.query(func.count(Favorite.id)).join(
        Article, Favorite.article_id == Article.id
    ).filter(Article.author_id == user.id).scalar()

    # 4. Количество полученных комментариев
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

    return user_sch.UserStatsResponse(
        username=user.username,
        articles_published=articles_published or 0,
        total_views=total_views,
        total_likes_received=total_likes_received or 0,
        total_comments_received=total_comments_received or 0,
        followers_count=followers_count or 0,
        following_count=following_count or 0,
        joined_date=joined_date
    )




