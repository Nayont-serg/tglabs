from sqlalchemy.ext.asyncio import create_async_engine
from app.videos.models import Video, VideoSnapshot
from app.database.Base import Base


async def init_db(async_db_url: str) -> None:
    engine = create_async_engine(async_db_url, echo=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
