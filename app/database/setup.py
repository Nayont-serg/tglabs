from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import create_async_engine


async def check_db_connection(async_db_url: str) -> None:
    engine = create_async_engine(async_db_url, echo=False)
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except OperationalError as e:
        raise RuntimeError("Database is not available") from e
    finally:
        await engine.dispose()
