import uuid

from sqlalchemy import String, Text, Enum as SAEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import Annex5Category, MitigationStatus


class R155Mapping(Base):
    __tablename__ = "r155_mappings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    threat_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("normalized_threats.id"), nullable=False
    )
    annex5_category: Mapped[Annex5Category] = mapped_column(SAEnum(Annex5Category), nullable=False)
    annex5_threat_id: Mapped[str] = mapped_column(String(20), nullable=False)
    mitigation_status: Mapped[MitigationStatus] = mapped_column(
        SAEnum(MitigationStatus), nullable=False, default=MitigationStatus.NOT_ASSESSED
    )
    mitigation_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    threat: Mapped["NormalizedThreat"] = relationship(back_populates="r155_mappings")
