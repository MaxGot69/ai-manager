from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from app.database import Base  # ← ИМПОРТИРУЕМ Base ИЗ database.py


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, server_default=func.now())


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    telegram_id = Column(String(100))
    name = Column(String(255))
    phone = Column(String(20))
    created_at = Column(DateTime, server_default=func.now())


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    role = Column(String(50))  # 'user' или 'assistant'
    text = Column(Text)
    created_at = Column(DateTime, server_default=func.now())


class Channel(Base):
    __tablename__ = "channels"

    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    type = Column(String(50))  # 'telegram', 'whatsapp', etc.
    token = Column(String(500))
    created_at = Column(DateTime, server_default=func.now())