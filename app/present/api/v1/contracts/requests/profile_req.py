from pydantic import BaseModel
from typing import Optional


class FollowRequest(BaseModel):
    """Запрос на подписку (используется в path параметрах, может быть пустым)"""
    pass  # Подписка не требует тела запроса