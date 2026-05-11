from sqlalchemy import Column, Integer, TIMESTAMP, func, ForeignKey, VARCHAR, Index
from app.db.database import Base
from sqlalchemy.orm import relationship
from app.models.tag import article_tag

"""ARTICLE"""
class Article(Base):
    __tablename__ = 'article'
    id = Column(Integer, primary_key=True, autoincrement=True, nullable=False)
    author_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    slug = Column(VARCHAR(50), nullable=False)
    title = Column(VARCHAR(50), nullable=False)
    description = Column(VARCHAR(500), nullable=False) # описание
    body = Column(VARCHAR(500), nullable=False)
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())
    updated_at = Column(TIMESTAMP, nullable=True, onupdate=func.now())

    # Relationships
    author = relationship("User", back_populates="articles")
    comments = relationship("Comment", back_populates="article", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="article", cascade="all, delete-orphan")
    tags = relationship("Tag", secondary=article_tag, back_populates="articles")  # 👈 добавляем связь с тегами
    __table_args__ = (
        Index('idx_article_author_id', 'author_id'),
        Index('idx_article_slug', 'slug'),
        Index('idx_article_created_at', 'created_at'),
    )
    views = Column(Integer, default=0, nullable=False)  #  добавляем поле просмотров