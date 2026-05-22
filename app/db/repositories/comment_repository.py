from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc, func
from typing import Optional, List, Tuple
from app.models.comment import Comment
from app.models.user import User
from app.models.article import Article


class CommentRepository:
    """Репозиторий для работы с комментариями в БД"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, article_id: int, author_id: int, body: str) -> Comment:
        """
        Создание нового комментария
        """
        comment = Comment(
            article_id=article_id,
            author_id=author_id,
            body=body
        )
        self.db.add(comment)
        self.db.commit()
        self.db.refresh(comment)
        return comment

    def get_by_id(self, comment_id: int) -> Optional[Comment]:
        """
        Получение комментария по ID с загрузкой автора
        """
        return self.db.query(Comment).options(
            joinedload(Comment.author),
            joinedload(Comment.article)
        ).filter(Comment.id == comment_id).first()

    def get_by_article(
            self,
            article_id: int,
            limit: int = 20,
            offset: int = 0,
            current_user_id: Optional[int] = None
    ) -> Tuple[List[Comment], int]:
        """
        Получение комментариев к статье с пагинацией
        """
        query = self.db.query(Comment).options(
            joinedload(Comment.author),
            joinedload(Comment.article)
        ).filter(Comment.article_id == article_id)

        # Сортировка по дате создания (новые первыми)
        query = query.order_by(desc(Comment.created_at))

        total = query.count()
        comments = query.offset(offset).limit(limit).all()

        return comments, total

    def update(self, comment: Comment, body: str) -> Comment:
        """
        Обновление комментария
        """
        comment.body = body
        comment.updated_at = func.now()

        self.db.commit()
        self.db.refresh(comment)
        return comment

    def delete(self, comment: Comment) -> None:
        """
        Удаление комментария
        """
        self.db.delete(comment)
        self.db.commit()

    def get_by_author(self, author_id: int, limit: int = 20, offset: int = 0) -> Tuple[List[Comment], int]:
        """
        Получение комментариев автора
        """
        query = self.db.query(Comment).options(
            joinedload(Comment.author),
            joinedload(Comment.article)
        ).filter(Comment.author_id == author_id)

        query = query.order_by(desc(Comment.created_at))

        total = query.count()
        comments = query.offset(offset).limit(limit).all()

        return comments, total

    def is_author(self, comment_id: int, user_id: int) -> bool:
        """
        Проверка, является ли пользователь автором комментария
        """
        comment = self.get_by_id(comment_id)
        return comment is not None and comment.author_id == user_id

    def get_comment_with_article(self, comment_id: int) -> Optional[Comment]:
        """
        Получение комментария вместе со статьей
        """
        return self.db.query(Comment).options(
            joinedload(Comment.author),
            joinedload(Comment.article)
        ).filter(Comment.id == comment_id).first()

    def get_count_by_article(self, article_id: int) -> int:
        """
        Получение количества комментариев у статьи
        """
        return self.db.query(Comment).filter(Comment.article_id == article_id).count()