# app/models.py
from sqlalchemy import (
    Column, Integer, String, DateTime,
    ForeignKey, Text, Float, Boolean, Date, Time
)
from sqlalchemy.sql import func
from app.database import Base


# ── Существующие модели ──────────────────────────────────

class Company(Base):
    __tablename__ = "companies"
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, server_default=func.now())


class User(Base):
    """Пользователь Telegram"""
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    telegram_id = Column(String(100), unique=True, index=True)
    username = Column(String(255), nullable=True)   # ← добавили
    full_name = Column(String(255), nullable=True)  # ← добавили
    name = Column(String(255))
    phone = Column(String(20))
    city = Column(String(100))
    created_at = Column(DateTime, server_default=func.now())


class Message(Base):
    """История сообщений для контекста GPT"""
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    role = Column(String(50))
    text = Column(Text)
    created_at = Column(DateTime, server_default=func.now())


class Channel(Base):
    """Каналы связи"""
    __tablename__ = "channels"
    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    type = Column(String(50))
    token = Column(String(500))
    created_at = Column(DateTime, server_default=func.now())


# ── Новые модели для бота ────────────────────────────────

class Provider(Base):
    """Поставщик услуг (салон, мастер, мастерская)"""
    __tablename__ = "providers"
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)
    city = Column(String(100), nullable=False)
    address = Column(String(500))
    phone = Column(String(20))
    description = Column(Text)
    rating = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())


class Service(Base):
    """Услуга провайдера"""
    __tablename__ = "services"
    id = Column(Integer, primary_key=True)
    provider_id = Column(Integer, ForeignKey("providers.id"))
    name = Column(String(255), nullable=False)
    price = Column(Integer, nullable=False)
    duration_minutes = Column(Integer, default=60)
    is_active = Column(Boolean, default=True)


class Booking(Base):
    """Запись клиента на услугу"""
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    provider_id = Column(Integer, ForeignKey("providers.id"))
    service_id = Column(Integer, ForeignKey("services.id"))
    client_name = Column(String(255))
    client_phone = Column(String(20))
    booking_date = Column(Date)
    booking_time = Column(Time)
    status = Column(String(50), default="pending")
    created_at = Column(DateTime, server_default=func.now())