from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Comment:
    """Комментарий - сущность домена"""
    id: Optional[int]
    body: str
    article_id: int
    author_id: int
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = None

    @classmethod
    def create(cls, body: str, article_id: int, author_id: int) -> 'Comment':
        """Фабричный метод - создание комментария"""
        return cls(
            id=None,
            body=body,
            article_id=article_id,
            author_id=author_id
        )

    def update(self, new_body: str) -> None:
        """Обновление комментария"""
        self.body = new_body
        self.updated_at = datetime.now()

    def can_be_edited_by(self, user_id: int) -> bool:
        """Может ли пользователь редактировать комментарий"""
        return self.author_id == user_id