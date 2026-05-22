from pydantic import BaseModel, Field
from typing import Dict, List, Any, Generic, TypeVar, Optional

T = TypeVar('T')


class ErrorResponse(BaseModel):
    """Стандартный ответ об ошибке"""
    error: str = Field(..., example="Authentication required")


class ValidationErrorResponse(BaseModel):
    """Ответ об ошибке валидации (422)"""
    errors: Dict[str, List[str]] = Field(
        ...,
        example={
            "email": ["can't be blank", "is invalid"],
            "password": ["is too short (minimum is 8 characters)"]
        }
    )


class PaginatedResponse(BaseModel, Generic[T]):
    """Ответ с пагинацией"""
    items: List[T]
    total: int
    limit: int
    offset: int
    has_more: bool