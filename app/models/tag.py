from sqlalchemy import Column, Integer, String, TIMESTAMP, func, Index, Table, ForeignKey
from sqlalchemy.orm import relationship
from app.db.database import Base

# Ассоциативная таблица для связи многие-ко-многим (Article - Tag)
article_tag = Table(
    'article_tag',
    Base.metadata,
    Column('article_id', Integer, ForeignKey('article.id', ondelete='CASCADE'), primary_key=True),
    Column('tag_id', Integer, ForeignKey('tag.id', ondelete='CASCADE'), primary_key=True)
)


class Tag(Base):
    __tablename__ = 'tag'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False, unique=True, index=True)
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())

    # Relationships
    articles = relationship("Article", secondary=article_tag, back_populates="tags")

    __table_args__ = (
        Index('idx_tag_name', 'name'),
    )