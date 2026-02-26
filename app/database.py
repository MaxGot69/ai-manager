from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# URL подключения к БД (берется из переменных окружения)
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5433/mydb")

# Создаем движок
engine = create_engine(DATABASE_URL)

# Создаем фабрику сессий
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для моделей
Base = declarative_base()

# Функция-зависимость для FastAPI (чтобы получать сессию в каждом запросе)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()