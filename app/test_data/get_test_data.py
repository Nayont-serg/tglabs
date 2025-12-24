import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

import aiofiles

from app.common.settings import settings
from app.database.core import get_transactional_session
from app.tables import init_db
from app.videos.models import Video, VideoSnapshot


async def get_test_data() -> tuple[List[Dict], List[Dict]]:
    videos_path = Path("videos.json")

    async with aiofiles.open(videos_path, "r", encoding="utf-8") as f:
        content = await f.read()
        file_data = json.loads(content)
        videos_data = file_data["videos"]

        all_snapshots = []
        for video in videos_data:
            if "snapshots" in video:
                for snapshot in video["snapshots"]:
                    snapshot["video_id"] = video["id"]
                    all_snapshots.append(snapshot)

        print(f"📊 Найдено {len(videos_data)} видео и {len(all_snapshots)} снимков")
        return videos_data, all_snapshots


def parse_datetime(dt_str: str) -> datetime:
    if dt_str.endswith("Z"):
        dt_str = dt_str[:-1] + "+00:00"
    return datetime.fromisoformat(dt_str)


async def create_video_from_data(video_data: Dict[str, Any]) -> Video:
    return Video(
        id=uuid.UUID(video_data["id"]),
        creator_id=uuid.UUID(video_data["creator_id"]),
        video_created_at=parse_datetime(video_data["video_created_at"]),
        views_count=video_data.get("views_count", 0),
        likes_count=video_data.get("likes_count", 0),
        comments_count=video_data.get("comments_count", 0),
        reports_count=video_data.get("reports_count", 0),
        created_at=parse_datetime(video_data["created_at"]),
        updated_at=parse_datetime(video_data["updated_at"]),
    )


async def create_snapshot_from_data(snapshot_data: Dict[str, Any]) -> VideoSnapshot:
    return VideoSnapshot(
        id=uuid.UUID(snapshot_data["id"]),
        video_id=uuid.UUID(snapshot_data["video_id"]),
        views_count=snapshot_data.get("views_count", 0),
        likes_count=snapshot_data.get("likes_count", 0),
        comments_count=snapshot_data.get("comments_count", 0),
        reports_count=snapshot_data.get("reports_count", 0),
        delta_views_count=snapshot_data.get("delta_views_count", 0),
        delta_likes_count=snapshot_data.get("delta_likes_count", 0),
        delta_comments_count=snapshot_data.get("delta_comments_count", 0),
        delta_reports_count=snapshot_data.get("delta_reports_count", 0),
        created_at=parse_datetime(snapshot_data["created_at"]),
        updated_at=parse_datetime(snapshot_data["updated_at"]),
    )


async def save_videos_to_db(videos_data: List[Dict], batch_size: int = 50):
    for i in range(0, len(videos_data), batch_size):
        batch = videos_data[i : i + batch_size]
        async with get_transactional_session() as session:
            for video_data in batch:
                try:
                    video = await create_video_from_data(video_data)
                    existing = await session.get(Video, video.id)
                    if existing:
                        for key, value in video.__dict__.items():
                            if not key.startswith("_"):
                                setattr(existing, key, value)
                    else:
                        session.add(video)
                except Exception:
                    continue
            await session.commit()


async def save_snapshots_to_db(snapshots_data: List[Dict], batch_size: int = 100):
    for i in range(0, len(snapshots_data), batch_size):
        batch = snapshots_data[i : i + batch_size]

        async with get_transactional_session() as session:
            for snapshot_data in batch:
                try:
                    snapshot = await create_snapshot_from_data(snapshot_data)
                    existing = await session.get(VideoSnapshot, snapshot.id)
                    if existing:
                        for key, value in snapshot.__dict__.items():
                            if not key.startswith("_"):
                                setattr(existing, key, value)
                    else:
                        session.add(snapshot)

                except Exception as e:
                    print(f"Ошибка при обработке  {snapshot_data.get('id')}: {e}")
                    continue

            await session.commit()


async def run_import():
    await init_db(str(settings.ASYNC_POSTGRES_DSN))
    videos_data, snapshots_data = await get_test_data()
    if not videos_data:
        return
    await save_videos_to_db(videos_data, batch_size=50)
    await save_snapshots_to_db(snapshots_data, batch_size=100)


if __name__ == "__main__":
    import asyncio

    asyncio.run(run_import())
