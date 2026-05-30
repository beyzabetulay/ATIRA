import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Float, Text, Enum as SAEnum, DateTime, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import ThreatSource


class NormalizedThreat(Base):
    __tablename__ = "normalized_threats"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cve_id: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    source: Mapped[ThreatSource] = mapped_column(SAEnum(ThreatSource), nullable=False)
    source_id: Mapped[str] = mapped_column(String(100), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    cvss_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    cvss_vector: Mapped[str | None] = mapped_column(String(200), nullable=True)
    cwe_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    cpe_list: Mapped[dict | None] = mapped_column(JSONB, nullable=True, default=list)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_modified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    references: Mapped[dict | None] = mapped_column(JSONB, nullable=True, default=list)
    raw_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    content_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    enrichment: Mapped["Enrichment"] = relationship(back_populates="threat", uselist=False, lazy="selectin")
    asset_mappings: Mapped[list["ThreatAssetMapping"]] = relationship(back_populates="threat", lazy="selectin")
    tara_assessments: Mapped[list["TaraAssessment"]] = relationship(back_populates="threat", lazy="selectin")
    r155_mappings: Mapped[list["R155Mapping"]] = relationship(back_populates="threat", lazy="selectin")
    attack_paths: Mapped[list["AttackPath"]] = relationship(back_populates="threat", lazy="selectin")

    __table_args__ = (
        Index("ix_threat_fulltext", "title", "description", postgresql_using="gin"),
    )
