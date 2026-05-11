from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional, List
from app.db.session import get_db
from app.aplication_logic.services.tag_service import TagService
from app.schemas.tag_sch import TagsListResponse, PopularTagsResponse, PopularTagResponse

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
    tags = TagService.get_all_tags(db)
    return TagsListResponse(tags=tags)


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
    popular_tags = TagService.get_popular_tags(db, min_count=min_count, limit=limit)

    tags_response = [PopularTagResponse(name=tag["name"], count=tag["count"]) for tag in popular_tags]

    return PopularTagsResponse(tags=tags_response)