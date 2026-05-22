from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class CommentDTO:
    """Внутренний DTO для передачи данных о комментарии"""
    id: int
    body: str
    article_id: int
    author_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None


@dataclass
class CommentCreateDTO:
    """DTO для создания комментария"""
    body: str
    article_id: int
    author_id: int


@dataclass
class CommentUpdateDTO:
    """DTO для обновления комментария"""
    body: str