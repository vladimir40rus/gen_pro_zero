from abc import ABC, abstractmethod
from typing import Optional, List, Tuple
from app.domain.entities.article_dom import Article


class ArticleRepository(ABC):
    """Абстракция репозитория статей"""

    @abstractmethod
    def save(self, article: Article) -> Article:
        """Сохранить статью"""
        pass

    @abstractmethod
    def get_by_id(self, article_id: int) -> Optional[Article]:
        """Получить статью по ID"""
        pass

    @abstractmethod
    def get_by_slug(self, slug: str) -> Optional[Article]:
        """Получить статью по slug"""
        pass

    @abstractmethod
    def get_all(self, filters: dict, limit: int, offset: int) -> Tuple[List[Article], int]:
        """Получить список статей с фильтрацией"""
        pass

    @abstractmethod
    def delete(self, article_id: int) -> None:
        """Удалить статью"""
        pass