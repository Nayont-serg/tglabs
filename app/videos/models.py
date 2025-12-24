import uuid
from datetime import datetime

from sqlalchemy import DateTime, func, BigInteger, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.Base import Base


class Video(Base):
    __tablename__ = "videos"
    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    creator_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
    )
    video_created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    views_count: Mapped[int] = mapped_column(
        BigInteger,
        default=0,
        nullable=False,
    )
    likes_count: Mapped[int] = mapped_column(
        BigInteger,
        default=0,
        nullable=False,
    )
    comments_count: Mapped[int] = mapped_column(
        BigInteger,
        default=0,
        nullable=False,
    )
    reports_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class VideoSnapshot(Base):
    __tablename__ = "video_snapshots"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    video_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("videos.id", ondelete="CASCADE"),
        nullable=False,
    )
    views_count: Mapped[int] = mapped_column(
        BigInteger,
        default=0,
        nullable=False,
    )
    likes_count: Mapped[int] = mapped_column(
        BigInteger,
        default=0,
        nullable=False,
    )
    comments_count: Mapped[int] = mapped_column(
        BigInteger,
        default=0,
        nullable=False,
    )
    reports_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    delta_views_count: Mapped[int] = mapped_column(
        BigInteger, default=0, nullable=False
    )
    delta_likes_count: Mapped[int] = mapped_column(
        BigInteger, default=0, nullable=False
    )
    delta_comments_count: Mapped[int] = mapped_column(
        BigInteger, default=0, nullable=False
    )
    delta_reports_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
