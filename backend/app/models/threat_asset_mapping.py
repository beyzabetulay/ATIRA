import uuid

from sqlalchemy import Float, Enum as SAEnum, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import MappingMethod


class ThreatAssetMapping(Base):
    __tablename__ = "threat_asset_mappings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    threat_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("normalized_threats.id"), nullable=False
    )
    asset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("automotive_assets.id"), nullable=False
    )
    mapping_confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.5)
    mapping_method: Mapped[MappingMethod] = mapped_column(SAEnum(MappingMethod), nullable=False)

    # Relationships
    threat: Mapped["NormalizedThreat"] = relationship(back_populates="asset_mappings")
    asset: Mapped["AutomotiveAsset"] = relationship(lazy="selectin")

    __table_args__ = (
        Index("ix_threat_asset_mapping_composite", "threat_id", "asset_id"),
    )
