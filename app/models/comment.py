from sqlalchemy import Column, Integer, String, TIMESTAMP, func, ForeignKey, VARCHAR, Index, CheckConstraint
from sqlalchemy.orm import relationship
from app.db.database import Base

"""COMMENT"""
class Comment(Base):
    __tablename__ = 'comment'
    id = Column(Integer, primary_key=True, autoincrement=True, nullable=False)
    article_id = Column(Integer, ForeignKey('article.id', ondelete='CASCADE'), nullable=False)
    author_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    body = Column(VARCHAR(500), nullable=False)
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())
    updated_at = Column(TIMESTAMP, nullable=True, onupdate=func.now())

    # Relationships
    article = relationship("Article", back_populates="comments")
    author = relationship("User", back_populates="comments")

    __table_args__ = (
        Index('idx_comment_article_id', 'article_id'),
        Index('idx_comment_author_id', 'author_id'),
        Index('idx_comment_created_at', 'created_at'),
    )