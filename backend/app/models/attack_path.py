import uuid
from datetime import datetime, timezone

from sqlalchemy import Integer, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class AttackPath(Base):
    __tablename__ = "attack_paths"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    threat_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("normalized_threats.id"), nullable=False
    )
    entry_point_asset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("automotive_assets.id"), nullable=False
    )
    target_asset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("automotive_assets.id"), nullable=False
    )
    path: Mapped[dict] = mapped_column(JSONB, nullable=False)  # Ordered array of asset UUIDs
    path_depth: Mapped[int] = mapped_column(Integer, nullable=False)
    computed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    threat: Mapped["NormalizedThreat"] = relationship(back_populates="attack_paths")
    entry_point: Mapped["AutomotiveAsset"] = relationship(foreign_keys=[entry_point_asset_id], lazy="selectin")
    target: Mapped["AutomotiveAsset"] = relationship(foreign_keys=[target_asset_id], lazy="selectin")
