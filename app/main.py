from fastapi import FastAPI
import uvicorn
from app.present.api.mainrouter import router as mainrouter
from app.core.config import settings

app = FastAPI(
    title=settings.title

)
app.include_router(mainrouter)


# @app.post("/users",tags=["Users управление пользователями и профилями"],
#           response_model=ResponseModel,
#           status_code=201,
#           summary="Регистрация пользователя",
#           description="Создает нового пользователя и возвращает JWT токен")

# def add_user(user: UserRequest):
#     users.append(user)
#     ver = UserResponseBase(
#             id=123,
#             username="johndoe",
#             email="john@example.com",
#             bio="Full-stack developer and tech writer",
#             image_url="https://storage.com/avatars/123.jpg",
#             created_at="2024-01-15T10:30:00Z",
#             updated_at="2024-02-20T15:45:00Z"
#         )
#     return ResponseModel(
#         user=ver
#     )

# @app.get("/user",
#          tags=["Users управление пользователями и профилями"],
#          response_model=UserSchema,
#          summary="Получить первого пользователя")
# def get_user():
#     if not users:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail={"ok": False, "msg": "Пользователи не найдены"}
#         )
#     return users[0].user


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)