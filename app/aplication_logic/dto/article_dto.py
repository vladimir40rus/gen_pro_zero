from dataclasses import dataclass
from typing import Optional, List
from datetime import datetime


@dataclass
class ArticleDTO:
    """Внутренний DTO для передачи данных о статье"""
    id: int
    slug: str
    title: str
    description: str
    body: str
    author_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    views: int = 0


@dataclass
class ArticleCreateDTO:
    """DTO для создания статьи"""
    title: str
    description: str
    body: str
    author_id: int
    tags: List[str] = None


@dataclass
class ArticleUpdateDTO:
    """DTO для обновления статьи"""
    title: Optional[str] = None
    description: Optional[str] = None
    body: Optional[str] = None