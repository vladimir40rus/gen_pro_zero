from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc, func
from typing import Optional, List, Tuple
from app.models.article import Article
from app.models.user import User
from app.models.favorite import Favorite
from app.models.comment import Comment
from app.models.tag import Tag


class ArticleRepository:
    """Репозиторий для работы со статьями в БД"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, author_id: int, slug: str, title: str, description: str, body: str) -> Article:
        """Создание новой статьи"""
        article = Article(
            author_id=author_id,
            slug=slug,
            title=title,
            description=description,
            body=body
        )
        self.db.add(article)
        self.db.commit()
        self.db.refresh(article)
        return article

    def get_by_slug(self, slug: str) -> Optional[Article]:
        """Получение статьи по slug"""
        return self.db.query(Article).options(
            joinedload(Article.author),
            joinedload(Article.favorites),
            joinedload(Article.comments),
            joinedload(Article.tags)
        ).filter(Article.slug == slug).first()

    def get_by_id(self, article_id: int) -> Optional[Article]:
        """Получение статьи по ID"""
        return self.db.query(Article).options(
            joinedload(Article.author),
            joinedload(Article.favorites),
            joinedload(Article.comments),
            joinedload(Article.tags)
        ).filter(Article.id == article_id).first()

    def get_all(
            self,
            current_user_id: Optional[int] = None,
            tag: Optional[str] = None,
            author: Optional[str] = None,
            favorited: Optional[str] = None,
            limit: int = 20,
            offset: int = 0
    ) -> Tuple[List[Article], int]:
        """Получение списка статей с фильтрацией"""
        query = self.db.query(Article).options(
            joinedload(Article.author),
            joinedload(Article.favorites),
            joinedload(Article.comments),
            joinedload(Article.tags)
        )

        # Фильтр по автору
        if author:
            query = query.join(Article.author).filter(User.username == author)

        # Фильтр по тегу
        if tag:
            query = query.join(Article.tags).filter(Tag.name == tag)

        # Фильтр по избранному
        if favorited:
            user = self.db.query(User).filter(User.username == favorited).first()
            if user:
                query = query.join(Article.favorites).filter(Favorite.user_id == user.id)
            else:
                return [], 0

        # Сортировка по дате создания (новые первыми)
        query = query.order_by(desc(Article.created_at))

        total = query.count()
        articles = query.offset(offset).limit(limit).all()

        return articles, total

    def get_feed(
            self,
            current_user_id: int,
            limit: int = 20,
            offset: int = 0
    ) -> Tuple[List[Article], int]:
        """Получение ленты статей (от подписанных авторов)"""
        from app.models.follower import Follower

        # Получаем ID пользователей, на которых подписан текущий пользователь
        following_ids = self.db.query(Follower.following_id).filter(
            Follower.follower_id == current_user_id
        ).subquery()

        query = self.db.query(Article).options(
            joinedload(Article.author),
            joinedload(Article.favorites),
            joinedload(Article.comments),
            joinedload(Article.tags)
        ).filter(Article.author_id.in_(following_ids))

        query = query.order_by(desc(Article.created_at))

        total = query.count()
        articles = query.offset(offset).limit(limit).all()

        return articles, total

    def update(
            self,
            article: Article,
            title: Optional[str] = None,
            description: Optional[str] = None,
            body: Optional[str] = None,
            slug: Optional[str] = None
    ) -> Article:
        """Обновление статьи"""
        if title is not None:
            article.title = title
        if description is not None:
            article.description = description
        if body is not None:
            article.body = body
        if slug is not None:
            article.slug = slug

        article.updated_at = func.now()
        self.db.commit()
        self.db.refresh(article)
        return article

    def delete(self, article: Article) -> None:
        """Удаление статьи"""
        self.db.delete(article)
        self.db.commit()

    def increment_views(self, article: Article) -> Article:
        """Увеличение счетчика просмотров"""
        article.views += 1
        self.db.commit()
        self.db.refresh(article)
        return article

    def get_popular(self, limit: int = 10) -> List[Article]:
        """Получение популярных статей (по количеству просмотров)"""
        return self.db.query(Article).options(
            joinedload(Article.author)
        ).order_by(desc(Article.views)).limit(limit).all()

    def get_by_author(self, author_id: int, limit: int = 20, offset: int = 0) -> Tuple[List[Article], int]:
        """Получение статей по автору"""
        query = self.db.query(Article).filter(Article.author_id == author_id)
        query = query.order_by(desc(Article.created_at))

        total = query.count()
        articles = query.offset(offset).limit(limit).all()

        return articles, total

    def slug_exists(self, slug: str, exclude_id: Optional[int] = None) -> bool:
        """Проверка существования slug"""
        query = self.db.query(Article).filter(Article.slug == slug)
        if exclude_id:
            query = query.filter(Article.id != exclude_id)
        return query.first() is not None