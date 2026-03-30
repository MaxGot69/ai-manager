from typing import List

from fastapi import FastAPI, Depends, HTTPException, Header, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.yandex_gpt import ask_yandex_gpt
from app.config import settings
from app.database import get_db
from app.models import Provider, Service, Booking


app = FastAPI(title="AI Manager API", version="1.0.0")


class ProviderBase(BaseModel):
    name: str
    category: str
    city: str
    address: str | None = None
    phone: str | None = None
    description: str | None = None
    rating: float | None = 0.0
    is_active: bool = True


class ProviderCreate(ProviderBase):
    pass


class ProviderOut(ProviderBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ServiceBase(BaseModel):
    name: str
    price: int
    duration_minutes: int = 60
    is_active: bool = True


class ServiceCreate(ServiceBase):
    provider_id: int


class ServiceOut(ServiceBase):
    id: int
    provider_id: int

    model_config = ConfigDict(from_attributes=True)


class BookingOut(BaseModel):
    id: int
    user_id: int
    provider_id: int
    service_id: int
    client_name: str | None
    client_phone: str | None
    booking_date: str | None
    booking_time: str | None
    status: str

    model_config = ConfigDict(from_attributes=True)


async def verify_api_key(x_api_key: str = Header(default="")) -> str:
    """Простая проверка API ключа для административных методов."""
    if not settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="API key is not configured on the server",
        )
    if x_api_key != settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )
    return x_api_key


@app.get("/")
async def root():
    return {"message": "AI Manager API is running"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}


@app.get("/test-gpt")
async def test_gpt(text: str = "Привет, как дела?"):
    """
    Тестовый эндпоинт для проверки YandexGPT.
    Пример: http://localhost:8000/test-gpt?text=Расскажи анекдот
    """
    response = await ask_yandex_gpt(text)
    return {"response": response}


@app.get(
    "/admin/providers",
    response_model=List[ProviderOut],
    dependencies=[Depends(verify_api_key)],
)
async def list_providers(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Provider))
    providers = result.scalars().all()
    return providers


@app.post(
    "/admin/providers",
    response_model=ProviderOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
)
async def create_provider(
    payload: ProviderCreate,
    db: AsyncSession = Depends(get_db),
):
    provider = Provider(**payload.model_dump())
    db.add(provider)
    await db.commit()
    await db.refresh(provider)
    return provider


@app.get(
    "/admin/services",
    response_model=List[ServiceOut],
    dependencies=[Depends(verify_api_key)],
)
async def list_services(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Service))
    services = result.scalars().all()
    return services


@app.post(
    "/admin/services",
    response_model=ServiceOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
)
async def create_service(
    payload: ServiceCreate,
    db: AsyncSession = Depends(get_db),
):
    # Проверяем, что провайдер существует
    provider_result = await db.execute(
        select(Provider).where(Provider.id == payload.provider_id)
    )
    provider = provider_result.scalar_one_or_none()
    if not provider:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provider not found",
        )

    service = Service(**payload.model_dump())
    db.add(service)
    await db.commit()
    await db.refresh(service)
    return service


@app.get(
    "/admin/bookings",
    response_model=List[BookingOut],
    dependencies=[Depends(verify_api_key)],
)
async def list_bookings(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Booking))
    bookings = result.scalars().all()
    # Pydantic v2 с from_attributes поддерживает ORM-объекты
    return bookings