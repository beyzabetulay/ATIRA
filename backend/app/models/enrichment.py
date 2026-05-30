import uuid
from datetime import datetime, timezone

from sqlalchemy import Enum as SAEnum, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import ExploitMaturity, AutomotiveAttackVector


class Enrichment(Base):
    __tablename__ = "enrichments"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    threat_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("normalized_threats.id"), unique=True, nullable=False
    )
    exploit_maturity: Mapped[ExploitMaturity] = mapped_column(
        SAEnum(ExploitMaturity), nullable=False, default=ExploitMaturity.NONE
    )
    automotive_attack_vector: Mapped[AutomotiveAttackVector | None] = mapped_column(
        SAEnum(AutomotiveAttackVector), nullable=True
    )
    automotive_context: Mapped[dict | None] = mapped_column(JSONB, nullable=True, default=dict)
    enriched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    threat: Mapped["NormalizedThreat"] = relationship(back_populates="enrichment")
