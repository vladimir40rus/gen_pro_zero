from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.tag import Tag
from app.core.get_current_user import get_current_user, get_current_user_required
from app.core.get_current_tag import get_current_tag, get_current_tag_with_auth
from app.db.repositories import TagRepository
from app.db.session import get_db
from app.aplication_logic.services.tag_service import TagService
from app.schemas.tag_sch import TagsListResponse, PopularTagsResponse, PopularTagResponse, TagResponse

router = APIRouter(prefix="/tags", tags=["Tags работа с тегами"])


# ========== GET /tags - ПОЛУЧЕНИЕ ВСЕХ ТЕГОВ ==========

@router.get(
    "",
    response_model=TagsListResponse,
    summary="Получение всех тегов",
    description="Возвращает список всех тегов в системе",
    responses={
        200: {
            "description": "Список тегов",
            "content": {
                "application/json": {
                    "example": {
                        "tags": ["javascript", "python", "fastapi", "sqlalchemy", "postgresql"]
                    }
                }
            }
        }
    }
)
async def get_all_tags(
        db: Session = Depends(get_db)
):
    """
    Получение всех тегов

    Возвращает список всех тегов, отсортированных по алфавиту.
    """
    repo = TagRepository(db)
    tags = repo.get_all(sort_by_count=False)

    tag_names = TagService.format_tags_list(tags)

    return TagsListResponse(tags=tag_names)


# ========== GET /tags/popular - ПОЛУЧЕНИЕ ПОПУЛЯРНЫХ ТЕГОВ ==========

@router.get(
    "/popular",
    response_model=PopularTagsResponse,
    summary="Получение популярных тегов",
    description="Возвращает теги, отсортированные по частоте использования",
    responses={
        200: {
            "description": "Популярные теги с количеством статей",
            "content": {
                "application/json": {
                    "example": {
                        "tags": [
                            {"name": "javascript", "count": 128},
                            {"name": "python", "count": 95},
                            {"name": "fastapi", "count": 42}
                        ]
                    }
                }
            }
        }
    }
)
async def get_popular_tags(
        min_count: int = Query(5, ge=1, description="Минимальное количество статей для включения в популярные"),
        limit: int = Query(10, ge=1, le=50, description="Максимальное количество тегов"),
        db: Session = Depends(get_db)
):
    """
    Получение популярных тегов

    - **min_count**: минимальное количество статей (по умолчанию 5)
    - **limit**: максимальное количество тегов (по умолчанию 10)

    Возвращает теги, отсортированные по убыванию количества статей.
    """
    repo = TagRepository(db)
    popular_tags = repo.get_popular(min_count=min_count, limit=limit)

    tags_response = [
        PopularTagResponse(name=tag["name"], count=tag["count"])
        for tag in popular_tags
    ]

    return PopularTagsResponse(tags=tags_response)


# ========== POST /tags - СОЗДАНИЕ ТЕГА (админ) ==========

@router.post(
    "",
    response_model=TagResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание тега",
    description="Создает новый тег (только для администраторов)",
    responses={
        201: {
            "description": "Тег создан",
            "content": {
                "application/json": {
                    "example": {
                        "id": 5,
                        "name": "fastapi",
                        "articles_count": 0,
                        "created_at": "2024-01-10T08:20:00Z"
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
        409: {
            "description": "Тег уже существует",
            "content": {
                "application/json": {
                    "example": {"error": "Tag already exists"}
                }
            }
        }
    }
)
async def create_tag(
        name: str = Query(..., description="Название тега", example="fastapi"),
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)  # TODO: добавить проверку админа
):
    """Создание нового тега (только для администраторов)"""
    repo = TagRepository(db)

    # Проверяем, существует ли уже такой тег
    if repo.exists(name):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"error": "Tag already exists"}
        )

    # Создаем тег
    tag = repo.create(name)

    return TagResponse(
        id=tag.id,
        name=tag.name,
        articles_count=0,
        created_at=tag.created_at
    )


# ========== DELETE /tags/{tag_id} - УДАЛЕНИЕ ТЕГА (админ) ==========

@router.delete(
    "/{tag_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удаление тега",
    description="Удаляет тег (только для администраторов)",
    responses={
        204: {"description": "Тег удален", "content": None},
        401: {"description": "Не аутентифицирован"},
        403: {"description": "Нет прав"},
        404: {"description": "Тег не найден"}
    }
)
async def delete_tag(
        tag: Tag = Depends(get_current_tag_with_auth),  # 👈 используем зависимость
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)  # TODO: добавить проверку админа
):
    """Удаление тега (только для администраторов)"""
    repo = TagRepository(db)
    repo.delete(tag)

    return None


# ========== GET /tags/{tag_id} - ПОЛУЧЕНИЕ ТЕГА ПО ID ==========

@router.get(
    "/{tag_id}",
    response_model=TagResponse,
    summary="Получение тега по ID",
    description="Возвращает информацию о теге",
    responses={
        200: {
            "description": "Тег найден",
            "content": {
                "application/json": {
                    "example": {
                        "id": 5,
                        "name": "javascript",
                        "articles_count": 42,
                        "created_at": "2024-01-10T08:20:00Z"
                    }
                }
            }
        },
        404: {"description": "Тег не найден"}
    }
)
async def get_tag_by_id(
        tag: Tag = Depends(get_current_tag),  # 👈 используем зависимость
        db: Session = Depends(get_db)
):
    """Получение тега по ID"""
    repo = TagRepository(db)
    articles_count = repo.get_article_count(tag.id)

    return TagResponse(
        id=tag.id,
        name=tag.name,
        articles_count=articles_count,
        created_at=tag.created_at
    )