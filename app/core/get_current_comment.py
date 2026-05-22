from typing import Optional
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.repositories.comment_repository import CommentRepository
from app.models.comment import Comment
from app.core.get_current_user import get_current_user_required


async def get_current_comment(
        comment_id: int,
        db: Session = Depends(get_db)
) -> Comment:
    """
    Получение текущего комментария по ID с проверкой существования.
    Используется как зависимость в эндпоинтах.
    """
    repo = CommentRepository(db)
    comment = repo.get_by_id(comment_id)

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Comment not found"}
        )

    return comment


async def get_current_comment_with_auth(
        comment_id: int,
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)
) -> Comment:
    """
    Получение текущего комментария с проверкой авторизации.
    """
    repo = CommentRepository(db)
    comment = repo.get_by_id(comment_id)

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Comment not found"}
        )

    return comment


async def get_comment_with_article(
        comment_id: int,
        db: Session = Depends(get_db)
) -> Comment:
    """
    Получение комментария вместе со статьей.
    """
    repo = CommentRepository(db)
    comment = repo.get_comment_with_article(comment_id)

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Comment not found"}
        )

    return comment