from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc, func
from typing import Optional, List, Tuple
from app.models.comment import Comment
from app.models.article import Article
from app.models.user import User


class CommentService:

    @staticmethod
    def get_comments(
            db: Session,
            article_id: int,
            current_user_id: Optional[int] = None,
            limit: int = 20,
            offset: int = 0
    ) -> Tuple[List[Comment], int]:
        """
        Получение комментариев к статье
        """
        # Сначала проверяем, существует ли статья
        article = db.query(Article).filter(Article.id == article_id).first()
        if not article:
            return [], 0

        # Запрос комментариев
        query = db.query(Comment).options(
            joinedload(Comment.author),
            joinedload(Comment.article)
        ).filter(Comment.article_id == article_id)

        # Сортировка по дате создания (новые первыми)
        query = query.order_by(desc(Comment.created_at))

        total = query.count()
        comments = query.offset(offset).limit(limit).all()

        return comments, total

    @staticmethod
    def enrich_comment_with_user_data(
            comment: Comment,
            current_user_id: Optional[int]
    ) -> dict:
        """
        Обогащает комментарий данными текущего пользователя
        """
        author = comment.author

        # Подсчет статистики автора
        articles_count = 0
        if hasattr(author, 'articles') and author.articles:
            articles_count = len(author.articles)

        followers_count = 0
        if hasattr(author, 'followers') and author.followers:
            followers_count = len(author.followers)

        following_count = 0
        if hasattr(author, 'following') and author.following:
            following_count = len(author.following)

        # Проверка, подписан ли пользователь на автора комментария
        is_following = False
        if current_user_id and author and hasattr(author, 'followers'):
            is_following = any(
                getattr(f, 'follower_id', None) == current_user_id
                for f in author.followers
            )

        comment_dict = {
            'id': comment.id,
            'body': comment.body,
            'article_id': comment.article_id,
            'created_at': comment.created_at,
            'updated_at': comment.updated_at,
            'author': {
                'username': author.username if author else "unknown",
                'bio': author.bio if author else None,
                'image_url': author.image_url if author else None,
                'following': is_following,
                'followers_count': followers_count,
                'following_count': following_count,
                'articles_count': articles_count
            }
        }

        return comment_dict

#=========================СОЗДАЕМ POST КОММЕНТАРИИ К ПОСТУ================
    @staticmethod
    def create_comment(
            db: Session,
            article_id: int,
            author_id: int,
            body: str
    ) -> Comment:
        """
        Создание нового комментария
        """
        # Проверяем, существует ли статья
        article = db.query(Article).filter(Article.id == article_id).first()
        if not article:
            raise ValueError("Article not found")

        # Создаем комментарий
        comment = Comment(
            article_id=article_id,
            author_id=author_id,
            body=body
        )

        db.add(comment)
        db.commit()
        db.refresh(comment)

        return comment

    #=========================Редактирование PUT КОММЕНТАРИИ К ПОСТУ================
    @staticmethod
    def update_comment(
            db: Session,
            comment: Comment,
            body: str
    ) -> Comment:
        """
        Обновление существующего комментария
        """
        comment.body = body
        comment.updated_at = func.now()

        db.commit()
        db.refresh(comment)

        return comment

    #=========================Удаление КОММЕНТАРИЯ К ПОСТУ================
    @staticmethod
    def delete_comment(
        db: Session,
        comment: Comment
    ) -> None:
        """
        Удаление комментария
        """
        db.delete(comment)
        db.commit()