from pydantic import BaseModel, Field


class CreateCommentRequest(BaseModel):
    """Запрос на создание комментария (POST /articles/{slug}/comments)"""
    body: str = Field(..., min_length=1, max_length=1000, example="Great article! Very helpful.")


class UpdateCommentRequest(BaseModel):
    """Запрос на обновление комментария (PUT /articles/{slug}/comments/{id})"""
    body: str = Field(..., min_length=1, max_length=1000, example="Updated comment text.")