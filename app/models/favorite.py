from sqlalchemy import Column, Integer, String, TIMESTAMP, func, ForeignKey, VARCHAR, Index, CheckConstraint
from sqlalchemy.orm import relationship

from app.db.database import Base
"""FAVORITE"""
class Favorite(Base):
    __tablename__ = 'favorite'
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True, nullable=False) # "Identifying Relationship" (идентифицирующая связь). Поле может быть одновременно и первичным ключом (PRIMARY KEY), и внешним ключом (FOREIGN KEY).
    article_id = Column(Integer, ForeignKey('article.id', ondelete='CASCADE'), primary_key=True, nullable=False)
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="favorites")
    article = relationship("Article", back_populates="favorites")

    __table_args__ = (
        Index('idx_favorite_article_id', 'article_id'),
        Index('idx_favorite_user_id', 'user_id'),
    )