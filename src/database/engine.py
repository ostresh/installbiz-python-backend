from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from src.config import settings


# Асинх движок для fastapi
async_engine = create_async_engine(
    settings.DATABASE_URL_ASYNC,
    echo=False,
    pool_size=20,
    max_overflow=10
)

# Синхр движок для celery воркеров
sync_engine = create_engine(
    settings.DATABASE_URL,
    echo=False,
    pool_size=20,
    max_overflow=10
)


# Фабрика асинх сессий для fastapi
AsyncSessionLocal = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Фабрика синх сессий для celery
SyncSessionLocal = sessionmaker(bind=sync_engine)


async def get_async_session():
    """
    Генератор асинх сессий для fastapi.
    
    """
    async with AsyncSessionLocal() as session:
        yield session