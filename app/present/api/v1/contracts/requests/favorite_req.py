from pydantic import BaseModel


class FavoriteRequest(BaseModel):
    """Запрос на добавление/удаление из избранного (не требует тела)"""
    pass