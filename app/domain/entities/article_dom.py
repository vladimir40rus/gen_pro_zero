from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from app.domain.value_objects.slug import Slug


@dataclass
class Article:
    """Статья - центральная сущность домена"""
    id: Optional[int]
    slug: Slug
    title: str
    description: str
    body: str
    author_id: int
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None
    views: int = 0
    tags: List[str] = field(default_factory=list)

    @classmethod
    def create(cls, title: str, description: str, body: str,
               author_id: int, tags: List[str] = None) -> 'Article':
        """Фабричный метод - создание новой статьи"""
        return cls(
            id=None,
            slug=Slug.from_title(title),
            title=title,
            description=description,
            body=body,
            author_id=author_id,
            tags=tags or []
        )

    def update(self, title: Optional[str] = None,
               description: Optional[str] = None,
               body: Optional[str] = None) -> None:
        """Обновление статьи (бизнес-правило)"""
        if title and title != self.title:
            self.title = title
            self.slug = Slug.from_title(title)
        if description:
            self.description = description
        if body:
            self.body = body
        self.updated_at = datetime.now()

    def can_be_edited_by(self, user_id: int) -> bool:
        """Может ли пользователь редактировать статью"""
        return self.author_id == user_id

    def increment_views(self) -> None:
        """Увеличение счетчика просмотров"""
        self.views += 1