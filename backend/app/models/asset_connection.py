import uuid

from sqlalchemy import Boolean, Enum as SAEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import ConnectionType


class AssetConnection(Base):
    __tablename__ = "asset_connections"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_asset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("automotive_assets.id"), nullable=False
    )
    target_asset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("automotive_assets.id"), nullable=False
    )
    connection_type: Mapped[ConnectionType] = mapped_column(SAEnum(ConnectionType), nullable=False)
    bidirectional: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    source_asset: Mapped["AutomotiveAsset"] = relationship(
        foreign_keys=[source_asset_id], back_populates="outgoing_connections"
    )
    target_asset: Mapped["AutomotiveAsset"] = relationship(
        foreign_keys=[target_asset_id], back_populates="incoming_connections"
    )
