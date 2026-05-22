from pydantic import BaseModel, Field


class CreateTagRequest(BaseModel):
    """Запрос на создание тега (POST /tags)"""
    name: str = Field(..., min_length=1, max_length=50, pattern=r'^[a-z0-9-]+$', example="javascript")