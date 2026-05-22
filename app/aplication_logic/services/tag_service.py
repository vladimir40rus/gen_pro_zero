from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Dict, Any
from app.models.tag import Tag
from app.models.article import article_tag


class TagService:
    """Сервис для бизнес-логики тегов"""

    @staticmethod
    def format_tag_response(tag: Tag, article_count: int = None) -> Dict[str, Any]:
        """
        Форматирование тега для ответа
        """
        return {
            "id": tag.id,
            "name": tag.name,
            "created_at": tag.created_at,
            "articles_count": article_count or 0
        }

    @staticmethod
    def format_tags_list(tags: List[Tag]) -> List[str]:
        """
        Форматирование списка тегов как список строк
        """
        return [tag.name for tag in tags]

    @staticmethod
    def format_popular_tags(popular_tags: List[dict]) -> List[dict]:
        """
        Форматирование популярных тегов
        """
        return [
            {"name": tag["name"], "count": tag["count"]}
            for tag in popular_tags
        ]

    @staticmethod
    def normalize_tag_name(name: str) -> str:
        """
        Нормализация имени тега
        """
        return name.lower().strip()

    @staticmethod
    def get_all_tags(db: Session) -> List[str]:
        """
        Получение всех тегов (только имена)
        """
        tags = db.query(Tag.name).order_by(Tag.name).all()
        return [tag[0] for tag in tags]

    @staticmethod
    def get_popular_tags(
            db: Session,
            min_count: int = 5,
            limit: int = 10
    ) -> List[dict]:
        """
        Получение популярных тегов (сортировка по количеству статей)
        """
        # Подсчет количества статей для каждого тега
        popular_tags = (
            db.query(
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

        return [{"name": tag[0], "count": tag[1]} for tag in popular_tags]

    @staticmethod
    def get_or_create_tag(db: Session, name: str) -> Tag:
        """
        Получение существующего тега или создание нового
        """
        name = name.lower().strip()
        tag = db.query(Tag).filter(Tag.name == name).first()

        if not tag:
            tag = Tag(name=name)
            db.add(tag)
            db.commit()
            db.refresh(tag)

        return tag

    @staticmethod
    def add_tags_to_article(
            db: Session,
            article_id: int,
            tag_names: List[str]
    ) -> None:
        """
        Добавление тегов к статье
        """
        from app.models.article import Article

        article = db.query(Article).filter(Article.id == article_id).first()
        if not article:
            return

        # Очищаем существующие теги
        article.tags.clear()

        # Добавляем новые теги
        for tag_name in tag_names:
            tag = TagService.get_or_create_tag(db, tag_name)
            if tag not in article.tags:
                article.tags.append(tag)

        db.commit()