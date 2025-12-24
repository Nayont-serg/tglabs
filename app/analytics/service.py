from datetime import date
from uuid import UUID
from sqlalchemy import select, func, and_, cast, Date

from app.database.core import get_transactional_session
from app.videos.models import Video, VideoSnapshot


class AnalyticsService:
    """Сервис для аналитических запросов"""

    @staticmethod
    async def get_total_videos_count() -> int:
        async with get_transactional_session() as session:
            result = await session.execute(select(func.count(Video.id)))
            return result.scalar_one()

    @staticmethod
    async def get_videos_by_creator_period(
        creator_id: UUID, start_date: date, end_date: date
    ) -> int:
        async with get_transactional_session() as session:
            result = await session.execute(
                select(func.count(Video.id)).where(
                    and_(
                        Video.creator_id == creator_id,
                        cast(Video.video_created_at, Date) >= start_date,
                        cast(Video.video_created_at, Date) <= end_date,
                    )
                )
            )
            return result.scalar_one()

    @staticmethod
    async def get_videos_with_more_than_views(views_threshold: int) -> int:
        async with get_transactional_session() as session:
            result = await session.execute(
                select(func.count(Video.id)).where(Video.views_count > views_threshold)
            )
            return result.scalar_one()

    @staticmethod
    async def get_total_views_growth_by_date(target_date: date) -> int:
        async with get_transactional_session() as session:
            result = await session.execute(
                select(func.sum(VideoSnapshot.delta_views_count)).where(
                    cast(VideoSnapshot.created_at, Date) == target_date
                )
            )
            return result.scalar_one() or 0

    @staticmethod
    async def get_unique_videos_with_views_on_date(target_date: date) -> int:
        async with get_transactional_session() as session:
            result = await session.execute(
                select(func.count(func.distinct(VideoSnapshot.video_id))).where(
                    and_(
                        cast(VideoSnapshot.created_at, Date) == target_date,
                        VideoSnapshot.delta_views_count > 0,
                    )
                )
            )
            return result.scalar_one()

    @staticmethod
    async def get_total_likes() -> int:
        async with get_transactional_session() as session:
            result = await session.execute(select(func.sum(Video.likes_count)))
            return result.scalar_one() or 0

    @staticmethod
    async def get_average_views() -> float:
        async with get_transactional_session() as session:
            result = await session.execute(select(func.avg(Video.views_count)))
            return round(result.scalar_one() or 0, 2)

    @staticmethod
    async def get_creator_video_count(creator_id: UUID) -> int:
        async with get_transactional_session() as session:
            result = await session.execute(
                select(func.count(Video.id)).where(Video.creator_id == creator_id)
            )
            return result.scalar_one()


analytics_service = AnalyticsService()
