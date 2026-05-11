from sqlalchemy import Column, Integer, String, TIMESTAMP, func, ForeignKey, VARCHAR, Index, CheckConstraint
from sqlalchemy.orm import relationship

from app.db.database import Base

"""FOLLOWER"""
class Follower(Base):
    __tablename__ = 'follower'
    # составной первичный ключ
    follower_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True,  nullable=False) # кто подписывается
    following_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True,  nullable=False) # на кого подписываются
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.now())

    # Relationships
    follower = relationship("User", foreign_keys=[follower_id], back_populates="following")
    following = relationship("User", foreign_keys=[following_id], back_populates="followers")

    __table_args__ = (
        CheckConstraint('follower_id != following_id', name='following_id_check'),
        Index('idx_follower_follower_id', 'follower_id'),
        Index('idx_follower_following_id', 'following_id'),
    )