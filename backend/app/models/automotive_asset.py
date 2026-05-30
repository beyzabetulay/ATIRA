import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Text, Enum as SAEnum, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import AssetCategory, SafetyRelevance


class AutomotiveAsset(Base):
    __tablename__ = "automotive_assets"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[AssetCategory] = mapped_column(SAEnum(AssetCategory), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    safety_relevance: Mapped[SafetyRelevance] = mapped_column(SAEnum(SafetyRelevance), nullable=False)
    parent_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("automotive_assets.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    children: Mapped[list["AutomotiveAsset"]] = relationship(back_populates="parent", lazy="selectin")
    parent: Mapped["AutomotiveAsset | None"] = relationship(
        back_populates="children", remote_side="AutomotiveAsset.id", lazy="selectin"
    )
    outgoing_connections: Mapped[list["AssetConnection"]] = relationship(
        foreign_keys="AssetConnection.source_asset_id", back_populates="source_asset", lazy="selectin"
    )
    incoming_connections: Mapped[list["AssetConnection"]] = relationship(
        foreign_keys="AssetConnection.target_asset_id", back_populates="target_asset", lazy="selectin"
    )
