import uuid
from datetime import datetime, timezone

from sqlalchemy import Integer, Text, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class TaraAssessment(Base):
    __tablename__ = "tara_assessments"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    threat_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("normalized_threats.id"), nullable=False
    )

    # Impact (ISO 21434) — 0–3
    impact_safety: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    impact_financial: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    impact_operational: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    impact_privacy: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Feasibility (ISO 21434) — 0–4
    feasibility_time: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    feasibility_expertise: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    feasibility_knowledge: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    feasibility_opportunity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Result
    risk_level: Mapped[int] = mapped_column(Integer, nullable=False, default=1, index=True)
    justification: Mapped[str | None] = mapped_column(Text, nullable=True)
    composite_score: Mapped[float | None] = mapped_column(nullable=True)

    # Audit
    assessed_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    assessed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    threat: Mapped["NormalizedThreat"] = relationship(back_populates="tara_assessments")
