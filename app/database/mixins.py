from typing import Any, Type, TypeVar
from fastapi import HTTPException, status
from sqlalchemy.future import select

from app.database.core import get_transactional_session

T = TypeVar("T", bound="ModelMixin")
TJ = TypeVar("TJ", bound="ModelMixin")


class ModelMixin:
    @classmethod
    async def get(cls: Type[T], **filter_kwargs: Any) -> T | None:
        async with get_transactional_session() as session:
            query = select(cls).filter_by(**filter_kwargs)
            result = await session.execute(query)
            return result.scalars().first()

    @classmethod
    async def get_or_404(cls: Type[T], **filter_kwargs: Any) -> T:
        obj = await cls.get(**filter_kwargs)
        if obj is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"{cls.__name__} not found",
            )
        return obj

    @classmethod
    async def filter(cls: Type[T], **filter_kwargs: Any) -> list[T]:
        async with get_transactional_session() as session:
            query = select(cls).filter_by(**filter_kwargs)
            result = await session.execute(query)
            return result.scalars().all()
