import uuid
from datetime import datetime, timezone

from sqlalchemy import Integer, Text, Enum as SAEnum, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.enums import ThreatSource, CollectionStatus


class CollectionRun(Base):
    __tablename__ = "collection_runs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source: Mapped[ThreatSource] = mapped_column(SAEnum(ThreatSource), nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    records_collected: Mapped[int] = mapped_column(Integer, default=0)
    records_new: Mapped[int] = mapped_column(Integer, default=0)
    records_updated: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[CollectionStatus] = mapped_column(
        SAEnum(CollectionStatus), nullable=False, default=CollectionStatus.RUNNING
    )
    error_log: Mapped[str | None] = mapped_column(Text, nullable=True)
