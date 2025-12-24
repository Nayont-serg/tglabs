import logging
from contextlib import asynccontextmanager
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.common.settings import settings

logger = logging.getLogger("app.database.core")


async_engine = create_async_engine(str(settings.ASYNC_POSTGRES_DSN), echo=True)

AsyncSessionFactory = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db_connection() -> Any:
    async with AsyncSessionFactory() as session:
        yield session


@asynccontextmanager
async def get_session() -> Any:
    async with AsyncSessionFactory() as session:
        try:
            yield session
        finally:
            await session.close()


@asynccontextmanager
async def get_transactional_session() -> Any:
    session = AsyncSessionFactory()

    try:
        yield session
        await session.commit()
    except Exception as e:
        await session.rollback()
        logger.info(f"Во время транзакции произошла ошибка: {e}")
        raise e
    finally:
        await session.close()
