from fastapi import APIRouter, Depends, HTTPException, status, Path, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.db.session import get_db
from app.aplication_logic.services.comment_service import CommentService
from app.models.comment import Comment
from app.schemas.comment_sch import CommentsResponse, CommentResponse, CommentResponseBase, NewCommentRequest,UpdateCommentRequest
from app.core.get_current_user import get_current_user, get_current_user_required
from app.models.article import Article

router = APIRouter(prefix="/articles/{slug}/comments", tags=["Comments управление комментариями"])


# ========== GET /articles/{slug}/comments - ПОЛУЧЕНИЕ КОММЕНТАРИЕВ ==========

@router.get(
    "",
    response_model=CommentsResponse,
    summary="Получение комментариев к статье",
    description="Возвращает все комментарии к указанной статье",
    responses={
        200: {
            "description": "Комментарии к статье",
            "content": {
                "application/json": {
                    "example": {
                        "comments": [
                            {
                                "id": 789,
                                "body": "Great article! Very helpful.",
                                "author": {
                                    "username": "johndoe",
                                    "bio": "Full-stack developer",
                                    "image_url": "https://storage.com/avatars/123.jpg",
                                    "following": False,
                                    "followers_count": 42,
                                    "following_count": 15,
                                    "articles_count": 7
                                },
                                "article_id": 456,
                                "created_at": "2024-02-02T10:30:00Z",
                                "updated_at": None
                            }
                        ]
                    }
                }
            }
        },
        404: {
            "description": "Статья не найдена",
            "content": {
                "application/json": {
                    "example": {"error": "Article not found"}
                }
            }
        }
    }
)
async def get_comments(
        slug: str = Path(..., description="Уникальный идентификатор статьи",
                         examples={"example": {"value": "how-to-learn-javascript-in-2024"}}),
        limit: int = Query(20, ge=1, le=100, description="Количество записей на странице"),
        offset: int = Query(0, ge=0, description="Смещение для пагинации"),
        db: Session = Depends(get_db),
        current_user_id: Optional[int] = Depends(get_current_user)
):
    """
    Получение комментариев к статье

    - **slug**: уникальный идентификатор статьи
    - **limit**: количество комментариев на странице (макс. 100)
    - **offset**: смещение для пагинации
    """
    # Находим статью по slug
    article = db.query(Article).filter(Article.slug == slug).first()

    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Article not found"}
        )

    # Получаем комментарии
    comments, total = CommentService.get_comments(
        db=db,
        article_id=article.id,
        current_user_id=current_user_id,
        limit=limit,
        offset=offset
    )

    # Обогащаем комментарии данными пользователя
    enriched_comments = []
    for comment in comments:
        enriched = CommentService.enrich_comment_with_user_data(
            comment=comment,
            current_user_id=current_user_id
        )
        enriched_comments.append(CommentResponseBase(**enriched))

    return CommentsResponse(comments=enriched_comments)


# ========== POST /articles/{slug}/comments - СОЗДАНИЕ КОММЕНТАРИЯ ==========

@router.post(
    "",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Добавление комментария",
    description="Добавляет новый комментарий к статье (только для авторизованных)",
    responses={
        201: {
            "description": "Комментарий добавлен",
            "content": {
                "application/json": {
                    "example": {
                        "comment": {
                            "id": 789,
                            "body": "Great article! Very helpful.",
                            "author": {
                                "username": "johndoe",
                                "bio": "Full-stack developer",
                                "image_url": "https://storage.com/avatars/123.jpg",
                                "following": False,
                                "followers_count": 42,
                                "following_count": 15,
                                "articles_count": 7
                            },
                            "article_id": 456,
                            "created_at": "2024-02-02T10:30:00Z",
                            "updated_at": None
                        }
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
        404: {
            "description": "Статья не найдена",
            "content": {
                "application/json": {
                    "example": {"error": "Article not found"}
                }
            }
        },
        422: {
            "description": "Ошибка валидации",
            "content": {
                "application/json": {
                    "example": {
                        "errors": {
                            "body": ["field required", "must be at least 1 character"]
                        }
                    }
                }
            }
        }
    }
)
async def create_comment(
        comment_data: NewCommentRequest,
        slug: str = Path(..., description="Уникальный идентификатор статьи",
                         examples={"example": {"value": "how-to-learn-javascript-in-2024"}}),

        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)
):
    """
    Добавление комментария к статье

    Требует авторизации. Создает новый комментарий от имени текущего пользователя.

    - **slug**: уникальный идентификатор статьи
    - **body**: текст комментария (обязательное поле)
    """
    # Находим статью по slug
    article = db.query(Article).filter(Article.slug == slug).first()

    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Article not found"}
        )

    try:
        # Создаем комментарий
        comment = CommentService.create_comment(
            db=db,
            article_id=article.id,
            author_id=current_user_id,
            body=comment_data.comment.body
        )

        # Обогащаем комментарий данными пользователя
        enriched = CommentService.enrich_comment_with_user_data(
            comment=comment,
            current_user_id=current_user_id
        )

        return CommentResponse(comment=CommentResponseBase(**enriched))

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": str(e)}
        )


# ========== PUT /articles/{slug}/comments/{id} - ОБНОВЛЕНИЕ КОММЕНТАРИЯ ==========

@router.put(
    "/{comment_id}",
    response_model=CommentResponse,
    summary="Редактирование комментария",
    description="Обновляет существующий комментарий (только автор)",
    responses={
        200: {
            "description": "Комментарий обновлен",
            "content": {
                "application/json": {
                    "example": {
                        "comment": {
                            "id": 789,
                            "body": "Updated comment text.",
                            "author": {
                                "username": "johndoe",
                                "bio": "Full-stack developer",
                                "image_url": "https://storage.com/avatars/123.jpg",
                                "following": False,
                                "followers_count": 42,
                                "following_count": 15,
                                "articles_count": 7
                            },
                            "article_id": 456,
                            "created_at": "2024-02-02T10:30:00Z",
                            "updated_at": "2024-02-02T11:15:00Z"
                        }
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
        403: {
            "description": "Нет прав (не автор)",
            "content": {
                "application/json": {
                    "example": {"error": "You don't have permission to edit this comment"}
                }
            }
        },
        404: {
            "description": "Комментарий или статья не найдены",
            "content": {
                "application/json": {
                    "example": {"error": "Comment not found"}
                }
            }
        },
        422: {
            "description": "Ошибка валидации",
            "content": {
                "application/json": {
                    "example": {
                        "errors": {
                            "body": ["field required", "must be at least 1 character"]
                        }
                    }
                }
            }
        }
    }
)
async def update_comment(
        comment_data: UpdateCommentRequest,
        slug: str = Path(..., description="Уникальный идентификатор статьи",
                         examples={"example": {"value": "how-to-learn-javascript-in-2024"}}),
        comment_id: int = Path(..., description="ID комментария", examples={"example": {"value": 789}}),

        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)
):
    """
    Редактирование комментария

    Требует авторизации. Обновить комментарий может только его автор.

    - **slug**: уникальный идентификатор статьи
    - **comment_id**: ID комментария
    - **body**: новый текст комментария
    """
    # Находим статью по slug
    article = db.query(Article).filter(Article.slug == slug).first()

    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Article not found"}
        )

    # Находим комментарий
    comment = db.query(Comment).filter(
        Comment.id == comment_id,
        Comment.article_id == article.id
    ).first()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Comment not found"}
        )

    # Проверяем, что текущий пользователь - автор комментария
    if comment.author_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error": "You don't have permission to edit this comment"}
        )

    # Обновляем комментарий
    updated_comment = CommentService.update_comment(
        db=db,
        comment=comment,
        body=comment_data.comment.body
    )

    # Обогащаем комментарий данными пользователя
    enriched = CommentService.enrich_comment_with_user_data(
        comment=updated_comment,
        current_user_id=current_user_id
    )

    return CommentResponse(comment=CommentResponseBase(**enriched))


# ========== DELETE /articles/{slug}/comments/{id} - УДАЛЕНИЕ КОММЕНТАРИЯ ==========

@router.delete(
    "/{comment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удаление комментария",
    description="Удаляет комментарий (только автор)",
    responses={
        204: {
            "description": "Комментарий удален",
            "content": None
        },
        401: {
            "description": "Не аутентифицирован",
            "content": {
                "application/json": {
                    "example": {"error": "Authentication required"}
                }
            }
        },
        403: {
            "description": "Нет прав (не автор)",
            "content": {
                "application/json": {
                    "example": {"error": "You don't have permission to delete this comment"}
                }
            }
        },
        404: {
            "description": "Комментарий или статья не найдены",
            "content": {
                "application/json": {
                    "example": {"error": "Comment not found"}
                }
            }
        }
    }
)
async def delete_comment(
        slug: str = Path(..., description="Уникальный идентификатор статьи",
                         examples={"example": {"value": "how-to-learn-javascript-in-2024"}}),
        comment_id: int = Path(..., description="ID комментария", examples={"example": {"value": 789}}),
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_required)
):
    """
    Удаление комментария

    Требует авторизации. Удалить комментарий может только его автор.

    - **slug**: уникальный идентификатор статьи
    - **comment_id**: ID комментария
    """
    # Находим статью по slug
    article = db.query(Article).filter(Article.slug == slug).first()

    if not article:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Article not found"}
        )

    # Находим комментарий
    comment = db.query(Comment).filter(
        Comment.id == comment_id,
        Comment.article_id == article.id
    ).first()

    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Comment not found"}
        )

    # Проверяем, что текущий пользователь - автор комментария
    if comment.author_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error": "You don't have permission to delete this comment"}
        )

    # Удаляем комментарий
    CommentService.delete_comment(db, comment)

    return None