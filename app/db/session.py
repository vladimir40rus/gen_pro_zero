from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DB_HOST = 'localhost'
DB_PORT = 5432
DB_USER = 'postgres'
DB_PASS = 'postgres'
DB_NAME = 'gendb'

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
# передаем юрл в движок
engine = create_engine(DATABASE_URL)
# генератор сессий - транзакций, набор инструкций, транзакция является атомарной
session_maker = sessionmaker(engine, expire_on_commit=False)
# Функция для получения сессии (для dependency injection в FastAPI)
def get_db():
    """Создает новую сессию БД и закрывает её после использования"""
    db = session_maker()
    try:
        yield db
    finally:
        db.close()