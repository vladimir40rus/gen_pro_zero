from typing import Optional
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.repositories.tag_repository import TagRepository
from app.core.get_current_user import get_current_user_required
from app.models.tag import Tag


async def get_current_tag(
        tag_id: int,
        db: Session = Depends(get_db)
) -> Tag:
    """
    Получение текущего тега по ID с проверкой существования.
    Используется как зависимость в эндпоинтах.
    """
    repo = TagRepository(db)
    tag = repo.get_by_id(tag_id)

    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Tag not found"}
        )

    return tag


async def get_tag_by_name(
        name: str,
        db: Session = Depends(get_db)
) -> Tag:
    """
    Получение тега по имени с проверкой существования.
    """
    repo = TagRepository(db)
    tag = repo.get_by_name(name)

    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": f"Tag '{name}' not found"}
        )

    return tag


async def get_current_tag_with_auth(
        tag_id: int,
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)
) -> Tag:
    """
    Получение текущего тега с проверкой авторизации (для админ-действий).
    """
    repo = TagRepository(db)
    tag = repo.get_by_id(tag_id)

    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Tag not found"}
        )

    return tag