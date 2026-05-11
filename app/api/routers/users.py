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

router = APIRouter()

@router.post("users/login",tags=["Authentication регистрация и аутентификация"], response_model=UserResponseWrapper, summary="Аутентификация пользователя")

async def login_user(
        login_data: LoginRequest,
        db: Session = Depends(get_db)
):
    """
    Проверяет credentials и возвращает JWT токен
    """
    # Аутентифицируем пользователя
    user = UserService.authenticate_user(
        db=db,
        email=login_data.user.email,
        password=login_data.user.password
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"errors": {"email or password": ["is invalid"]}}
        )

    # Формируем ответ с токеном-заглушкой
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
def create_user(request: user_sch.UserRequest):
    """
    Создать нового пользователя.

    Ожидает JSON:
    {
        "user": {
            "username": "johndoe",
            "email": "john@example.com",
            "password": "SecurePass123"
        }
    }
    """
    with session_maker() as session:
        user_data = request.user

        # Проверяем, не существует ли уже такой username
        existing_username = session.execute(
            select(User).where(User.username == user_data.username)
        ).scalar_one_or_none()

        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already exists"
            )

        # Проверяем, не существует ли уже такой email
        existing_email = session.execute(
            select(User).where(User.email == user_data.email)
        ).scalar_one_or_none()

        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )

        # Создаем пользователя с хешированным паролем
        user = User(
            username=user_data.username,
            email=user_data.email,
            password_hash=user_data.password,
            bio=None,
            image_url=None
        )

        session.add(user)
        session.commit()
        session.refresh(user)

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
def get_users():
    with session_maker() as session:
        #Получаем первого пользователя
        user = session.execute(select(User).where(User.id == 1)).scalar_one_or_none()
        # .scalar_one_or_none() возвращает один объект или None
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "User not found"}
            )
        # Преобразуем в Pydantic модель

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
def update_user(request: user_sch.UpdateUserRequest):
    """
    Обновить профиль текущего пользователя.

    В реальном приложении здесь должен быть Depends(get_current_user).
    Сейчас обновляет первого пользователя (для тестирования).

    Ожидает JSON:
    {
        "user": {
            "username": "johndoe_updated",
            "email": "john.new@example.com",
            "bio": "Updated bio",
            "image_url": "https://storage.com/avatars/123-new.jpg"
        }
    }
    """
    with session_maker() as session:
        # Временно получаем первого пользователя
        # В реальном приложении: current_user = Depends(get_current_user)
        user = session.execute(select(User).limit(1)).scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "User not found"}
            )

        update_data = request.user
        errors = {}

        # Обновляем username (если передан)
        if update_data.username is not None:
            # Проверяем, не занят ли новый username другим пользователем
            existing_username = session.execute(
                select(User).where(
                    User.username == update_data.username,
                    User.id != user.id
                )
            ).scalar_one_or_none()

            if existing_username:
                errors["username"] = ["has already been taken"]
            else:
                user.username = update_data.username

        # Обновляем email (если передан)
        if update_data.email is not None:
            existing_email = session.execute(
                select(User).where(
                    User.email == update_data.email,
                    User.id != user.id
                )
            ).scalar_one_or_none()

            if existing_email:
                errors["email"] = ["has already been taken"]
            else:
                user.email = update_data.email

        # Если есть ошибки, возвращаем 422
        if errors:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={"errors": errors}
            )

        # Обновляем bio (если передан)
        if update_data.bio is not None:
            user.bio = update_data.bio

        # Обновляем image_url (если передан)
        if update_data.image_url is not None:
            user.image_url = update_data.image_url

        session.commit()
        session.refresh(user)

        # Формируем ответ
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
def get_user_stats(username: str):
    """
    Получить статистику пользователя по username.

    - **username**: имя пользователя (например, johndoe)
    """
    with session_maker() as session:
        # Находим пользователя
        user = session.execute(
            select(User).where(User.username == username)
        ).scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "User not found"}
            )

        # 1. Количество опубликованных статей
        articles_published = session.execute(
            select(func.count()).select_from(Article).where(Article.author_id == user.id)
        ).scalar_one()

        # 2. Общее количество просмотров (если есть поле views, иначе 0)
        # Если у вас нет поля views в модели Article, ставим 0
        # total_views = session.execute(
        #     select(func.sum(Article.views)).where(Article.author_id == user.id)
        # ).scalar_one() or 0
        total_views = 0  # Временно, если нет поля views

        # 3. Количество полученных лайков (лайки на статьях пользователя)
        total_likes_received = session.execute(
            select(func.count()).select_from(Favorite).join(
                Article, Favorite.article_id == Article.id
            ).where(Article.author_id == user.id)
        ).scalar_one()

        # 4. Количество полученных комментариев (комментарии на статьях пользователя)
        total_comments_received = session.execute(
            select(func.count()).select_from(Comment).join(
                Article, Comment.article_id == Article.id
            ).where(Article.author_id == user.id)
        ).scalar_one()

        # 5. Количество подписчиков
        followers_count = session.execute(
            select(func.count()).select_from(Follower).where(Follower.following_id == user.id)
        ).scalar_one()

        # 6. Количество подписок
        following_count = session.execute(
            select(func.count()).select_from(Follower).where(Follower.follower_id == user.id)
        ).scalar_one()

        # 7. Дата регистрации
        joined_date = user.created_at.date()

        return user_sch.UserStatsResponse(
            username=user.username,
            articles_published=articles_published,
            total_views=total_views,
            total_likes_received=total_likes_received,
            total_comments_received=total_comments_received,
            followers_count=followers_count,
            following_count=following_count,
            joined_date=joined_date
        )




