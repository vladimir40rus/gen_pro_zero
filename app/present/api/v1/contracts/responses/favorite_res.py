from pydantic import BaseModel
from .article_res import ArticleResponse


class FavoriteResponse(BaseModel):
    """Ответ после добавления/удаления из избранного"""
    article: ArticleResponse