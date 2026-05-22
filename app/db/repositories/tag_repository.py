from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc
from typing import Optional, List, Tuple
from app.models.tag import Tag
from app.models.article import article_tag


class TagRepository:
    """Репозиторий для работы с тегами в БД"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, name: str) -> Tag:
        """
        Создание нового тега
        """
        # Приводим к нижнему регистру и убираем пробелы
        name = name.lower().strip()

        tag = Tag(name=name)
        self.db.add(tag)
        self.db.commit()
        self.db.refresh(tag)
        return tag

    def get_by_id(self, tag_id: int) -> Optional[Tag]:
        """
        Получение тега по ID
        """
        return self.db.query(Tag).filter(Tag.id == tag_id).first()

    def get_by_name(self, name: str) -> Optional[Tag]:
        """
        Получение тега по имени
        """
        return self.db.query(Tag).filter(Tag.name == name.lower().strip()).first()

    def get_or_create(self, name: str) -> Tag:
        """
        Получение существующего тега или создание нового
        """
        name = name.lower().strip()
        tag = self.get_by_name(name)

        if not tag:
            tag = self.create(name)

        return tag

    def get_all(self, sort_by_count: bool = False, limit: int = None) -> List[Tag]:
        """
        Получение всех тегов
        """
        query = self.db.query(Tag)

        if sort_by_count:
            # Сортировка по количеству статей
            query = query.outerjoin(
                article_tag, Tag.id == article_tag.c.tag_id
            ).group_by(Tag.id).order_by(desc(func.count(article_tag.c.article_id)))

        query = query.order_by(Tag.name)

        if limit:
            query = query.limit(limit)

        return query.all()

    def get_popular(
            self,
            min_count: int = 1,
            limit: int = 10
    ) -> List[dict]:
        """
        Получение популярных тегов с количеством статей
        """
        result = (
            self.db.query(
                Tag.name,
                func.count(article_tag.c.article_id).label('count')
            )
            .join(article_tag, Tag.id == article_tag.c.tag_id)
            .group_by(Tag.id)
            .having(func.count(article_tag.c.article_id) >= min_count)
            .order_by(desc('count'))
            .limit(limit)
            .all()
        )

        return [{"name": r[0], "count": r[1]} for r in result]

    def get_article_count(self, tag_id: int) -> int:
        """
        Получение количества статей с данным тегом
        """
        return self.db.query(article_tag).filter(
            article_tag.c.tag_id == tag_id
        ).count()

    def add_to_article(self, tag_id: int, article_id: int) -> None:
        """
        Добавление тега к статье
        """
        from app.models.article import Article

        article = self.db.query(Article).filter(Article.id == article_id).first()
        tag = self.get_by_id(tag_id)

        if article and tag and tag not in article.tags:
            article.tags.append(tag)
            self.db.commit()

    def remove_from_article(self, tag_id: int, article_id: int) -> None:
        """
        Удаление тега из статьи
        """
        from app.models.article import Article

        article = self.db.query(Article).filter(Article.id == article_id).first()
        tag = self.get_by_id(tag_id)

        if article and tag and tag in article.tags:
            article.tags.remove(tag)
            self.db.commit()

    def update(self, tag: Tag, name: str) -> Tag:
        """
        Обновление тега
        """
        tag.name = name.lower().strip()
        self.db.commit()
        self.db.refresh(tag)
        return tag

    def delete(self, tag: Tag) -> None:
        """
        Удаление тега
        """
        self.db.delete(tag)
        self.db.commit()

    def exists(self, name: str) -> bool:
        """
        Проверка существования тега
        """
        return self.get_by_name(name) is not None

    def sync_article_tags(self, article_id: int, tag_names: List[str]) -> None:
        """
        Синхронизация тегов статьи (заменяет все существующие теги)
        """
        from app.models.article import Article

        article = self.db.query(Article).filter(Article.id == article_id).first()
        if not article:
            return

        # Очищаем существующие теги
        article.tags.clear()

        # Добавляем новые теги
        for tag_name in tag_names:
            tag = self.get_or_create(tag_name)
            if tag not in article.tags:
                article.tags.append(tag)

        self.db.commit()