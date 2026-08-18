
from sqlalchemy import Integer, Float, DateTime, Index, func, BigInteger, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime

import shared.enums
from infrastructure.persistence.database import Base
from infrastructure.persistence.helper.enum_type import EnumType


class MediaSignals(Base):
    __tablename__ = "media_signals"

    media_id: Mapped[BigInteger] = mapped_column(ForeignKey("medias.id", ondelete="CASCADE"), primary_key=True)

    media_type: Mapped[shared.enums.MediaType] = mapped_column(EnumType(shared.enums.MediaType), nullable=False)

    shuffle_seq: Mapped[float] = mapped_column(Float, server_default="0.0", index=True)
    explore_seq: Mapped[float] = mapped_column(Float, server_default="0.0", index=True)

    popularity_score: Mapped[float] = mapped_column(Float, server_default="0.0", index=True)
    preference_score: Mapped[float] = mapped_column(Float, server_default="0.0", index=True)
    engagement_score: Mapped[float] = mapped_column(Float, server_default="0.0", index=True)

    play_count: Mapped[int] = mapped_column(Integer, server_default="0")
    preview_count: Mapped[int] = mapped_column(Integer, server_default="0")
    impression_count: Mapped[int] = mapped_column(Integer, server_default="0")
    skip_count: Mapped[int] = mapped_column(Integer, server_default="0")
    exposure_count: Mapped[int] = mapped_column(Integer, server_default="0")
    completion_rate: Mapped[float] = mapped_column(Float, server_default="0.0")

    last_served_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_engaged_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        # 针对冷门筛选的复合索引：先找分数低的，再按冷门进度排
        Index("idx_cold_discovery_v2", "popularity_score", "explore_seq"),
        # 针对交互活跃度的索引
        Index("idx_interact_score_v2", "engagement_score"),
    )
