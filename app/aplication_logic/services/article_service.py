from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc, func
from typing import Optional, Tuple, List
import re

from app.aplication_logic.services.tag_service import TagService
from app.models.article import Article
from app.models.user import User
from app.models.favorite import Favorite
from app.models.comment import Comment


def simple_slugify(text: str) -> str:
    """Простая функция для генерации slug из текста"""
    text = text.lower()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    text = text.strip('-')
    return text[:50]


class ArticleService:

    @staticmethod
    def create_article(
            db: Session,
            author_id: int,
            title: str,
            description: str,
            body: str,
            tags: Optional[List[str]] = None
    ) -> Article:
        """Создание новой статьи"""
        # Проверяем, существует ли автор
        author = db.query(User).filter(User.id == author_id).first()
        if not author:
            # Если нет - берем первого пользователя
            author = db.query(User).first()
            if author:
                author_id = author.id
                print(f"Используем пользователя с ID: {author_id}")
            else:
                # Создаем тестового пользователя
                # from sqlalchemy import func
                author = User(
                    username="testuser",
                    email="test@example.com",
                    password_hash="temporary",
                    created_at=func.now()
                )
                db.add(author)
                db.commit()
                db.refresh(author)
                author_id = author.id
                print(f"Создан тестовый пользователь с ID: {author_id}")

        # Генерируем slug
        base_slug = simple_slugify(title)
        slug = base_slug
        counter = 1

        while db.query(Article).filter(Article.slug == slug).first():
            slug = f"{base_slug}-{counter}"
            counter += 1

        article = Article(
            author_id=author_id,
            slug=slug,
            title=title,
            description=description,
            body=body
        )

        db.add(article)
        db.commit()
        db.refresh(article)
        # Добавляем теги
        if tags:
            TagService.add_tags_to_article(db, article.id, tags)
        return article

    @staticmethod
    def get_articles(
            db: Session,
            current_user_id: Optional[int],
            tag: Optional[str] = None,
            author: Optional[str] = None,
            favorited: Optional[str] = None,
            limit: int = 20,
            offset: int = 0
    ) -> Tuple[List[Article], int]:
        """Получение списка статей с фильтрацией"""
        query = db.query(Article).options(joinedload(Article.author))

        if author:
            query = query.join(Article.author).filter(User.username == author)

        if favorited:
            user = db.query(User).filter(User.username == favorited).first()
            if user:
                query = query.join(Article.favorites).filter(Favorite.user_id == user.id)
            else:
                return [], 0

        query = query.order_by(desc(Article.created_at))

        total = query.count()
        articles = query.offset(offset).limit(limit).all()

        return articles, total

    @staticmethod
    def enrich_article_with_user_data(
            article: Article,
            current_user_id: Optional[int]
    ) -> dict:
        """Обогащает статью данными текущего пользователя"""
        # Получаем количество лайков
        favorites_count = 0
        if hasattr(article, 'favorites') and article.favorites:
            favorites_count = len(article.favorites)
        # Проверка, добавил ли пользователь статью в избранное
        favorited = False
        if current_user_id and hasattr(article, 'favorites') and article.favorites:
            favorited = any(
                getattr(fav, 'user_id', None) == current_user_id
                for fav in article.favorites
            )

        # Получаем количество комментариев
        comments_count = 0
        if hasattr(article, 'comments') and article.comments:
            comments_count = len(article.comments)

        # Получаем теги статьи
        tags = [tag.name for tag in article.tags] if hasattr(article, 'tags') and article.tags else []
        article_dict = {
            'id': article.id,
            'slug': article.slug,
            'title': article.title,
            'description': article.description,
            'body': article.body,
            'created_at': article.created_at,
            'updated_at': article.updated_at,
            'favorites_count': favorites_count,
            'comments_count': comments_count,
            'tags': tags,
            'author': {
                'username': article.author.username if article.author else "unknown",
                'bio': article.author.bio if article.author else None,
                'image_url': article.author.image_url if article.author else None,
                'following': False
            },
            'favorited': favorited
        }

        # Если пользователь авторизован, проверяем подписку и лайк
        if current_user_id and article.author:
            # Проверка подписки на автора
            if hasattr(article.author, 'followers'):
                is_following = any(
                    getattr(f, 'follower_id', None) == current_user_id
                    for f in article.author.followers
                )
                article_dict['author']['following'] = is_following

            # Проверка, лайкнул ли пользователь статью
            if hasattr(article, 'favorites') and article.favorites:
                article_dict['favorited'] = any(
                    getattr(fav, 'user_id', None) == current_user_id
                    for fav in article.favorites
                )

        return article_dict

    @staticmethod
    def get_article_by_slug(
            db: Session,
            slug: str,
            current_user_id: Optional[int] = None
    ) -> Optional[Article]:
        """Получение статьи по slug"""
        article = db.query(Article).options(
            joinedload(Article.author),
            joinedload(Article.favorites),
            joinedload(Article.comments)
        ).filter(Article.slug == slug).first()

        return article


    @staticmethod
    def update_article(
            db: Session,
            article: Article,
            title: Optional[str] = None,
            description: Optional[str] = None,
            body: Optional[str] = None
    ) -> Article:
        """
        Обновление существующей статьи
        """
        # Обновляем slug если изменился заголовок
        if title is not None and title != article.title:
            base_slug = simple_slugify(title)
            slug = base_slug
            counter = 1

            # Проверяем уникальность нового slug
            while db.query(Article).filter(
                    Article.slug == slug,
                    Article.id != article.id
            ).first():
                slug = f"{base_slug}-{counter}"
                counter += 1

            article.slug = slug
            article.title = title

        # Обновляем остальные поля
        if description is not None:
            article.description = description

        if body is not None:
            article.body = body

        # Обновляем timestamp
        article.updated_at = func.now()

        db.commit()
        db.refresh(article)

        return article
#==================УДАЛЕНИЕ СТАТЬИ================
    @staticmethod
    def delete_article(
        db: Session,
        article: Article
    ) -> None:
        """
        Удаление статьи и всех связанных данных
        (комментарии, лайки удаляются каскадно благодаря cascade="all, delete-orphan")
        """
        db.delete(article)
        db.commit()

#==================ПОИСК СТАТЬИ================
    @staticmethod
    def search_articles(
            db: Session,
            query: str,
            current_user_id: Optional[int] = None,
            tag: Optional[str] = None,
            author: Optional[str] = None,
            limit: int = 20,
            offset: int = 0,
            sort: str = "relevance"
    ) -> Tuple[List[Article], int]:
        """
        Полнотекстовый поиск статей
        """
        from sqlalchemy import or_, func as sa_func

        # Базовый запрос
        base_query = db.query(Article).options(
            joinedload(Article.author),
            joinedload(Article.favorites),
            joinedload(Article.comments)
        )

        # Полнотекстовый поиск по title, description, body
        search_terms = f"%{query}%"
        search_filter = or_(
            Article.title.ilike(search_terms),
            Article.description.ilike(search_terms),
            Article.body.ilike(search_terms)
        )
        base_query = base_query.filter(search_filter)

        # Фильтр по тегу (TODO: добавить когда появится модель Tag)
        if tag:
            # Временно - поиск по тегам в теле статьи
            base_query = base_query.filter(Article.body.ilike(f"%{tag}%"))

        # Фильтр по автору
        if author:
            base_query = base_query.join(Article.author).filter(User.username == author)

        # Сортировка
        if sort == "newest":
            base_query = base_query.order_by(desc(Article.created_at))
        elif sort == "oldest":
            base_query = base_query.order_by(Article.created_at)
        else:  # relevance - по релевантности (сначала точные совпадения)
            # Сортируем по длине заголовка (чем ближе к длине запроса, тем точнее)
            # и по позиции вхождения
            base_query = base_query.order_by(
                desc(Article.title.ilike(f"%{query}%")),
                desc(Article.description.ilike(f"%{query}%")),
                desc(Article.created_at)
            )

        total = base_query.count()
        articles = base_query.offset(offset).limit(limit).all()

        return articles, total

    @staticmethod
    def get_feed_articles(
            db: Session,
            current_user_id: int,
            limit: int = 20,
            offset: int = 0
    ) -> Tuple[List[Article], int]:
        """
        Получение ленты статей (от авторов, на которых подписан пользователь)
        """
        from app.models.follower import Follower

        # Получаем список ID пользователей, на которых подписан текущий пользователь
        following_subquery = db.query(Follower.following_id).filter(
            Follower.follower_id == current_user_id
        ).subquery()

        # Получаем статьи от подписанных авторов
        query = db.query(Article).options(
            joinedload(Article.author),
            joinedload(Article.favorites),
            joinedload(Article.comments),
            joinedload(Article.tags)
        ).filter(Article.author_id.in_(following_subquery))

        # Сортировка по дате создания (новые первыми)
        query = query.order_by(desc(Article.created_at))

        total = query.count()
        articles = query.offset(offset).limit(limit).all()

        return articles, total

def get_art_service():
    return ArticleService()
