"""initial schema — all tables and enum types

Revision ID: 0001
Revises:
Create Date: 2026-06-03
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

# Pre-declare every enum with create_type=False so op.create_table never tries
# to CREATE TYPE — we do that explicitly in upgrade() below.
_userrole = sa.Enum("analyst", "manager", "admin", name="userrole", create_type=False)
_assetcategory = sa.Enum("ECU", "TCU", "IVI", "ADAS", "V2X", "IVN", "OBD", "OTA", "CLOUD", "KEY", name="assetcategory", create_type=False)
_safetyrelevance = sa.Enum("critical", "high", "medium", "low", name="safetyrelevance", create_type=False)
_connectiontype = sa.Enum(
    "can_bus", "can_fd", "automotive_ethernet", "lin", "flexray",
    "wireless_bt", "wireless_wifi", "wireless_cellular", "wireless_v2x",
    "physical_usb", "physical_obd", "physical_debug",
    name="connectiontype", create_type=False,
)
_threatsource = sa.Enum("nvd", "nhtsa", "github_ghsa", "exploitdb", "cisa_kev", name="threatsource", create_type=False)
_collectionstatus = sa.Enum("running", "completed", "failed", name="collectionstatus", create_type=False)
_exploitmaturity = sa.Enum("none", "poc", "functional", "weaponized", name="exploitmaturity", create_type=False)
_automotiveattackvector = sa.Enum("network_remote", "vehicle_adjacent", "local_wired", "physical", name="automotiveattackvector", create_type=False)
_mappingmethod = sa.Enum("cpe_match", "keyword", "manual", name="mappingmethod", create_type=False)
_annex5category = sa.Enum(
    "backend_servers", "communication_channels", "update_procedures",
    "human_actions", "external_connectivity", "data_code", "vehicle_vulnerabilities",
    name="annex5category", create_type=False,
)
_mitigationstatus = sa.Enum(
    "not_assessed", "identified", "in_progress", "mitigated", "accepted",
    name="mitigationstatus", create_type=False,
)


def upgrade() -> None:
    bind = op.get_bind()

    # Extensions & enum types — created once, referenced by multiple tables
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gin")
    for enum in (
        _userrole, _assetcategory, _safetyrelevance, _connectiontype,
        _threatsource, _collectionstatus, _exploitmaturity,
        _automotiveattackvector, _mappingmethod, _annex5category, _mitigationstatus,
    ):
        enum.create(bind, checkfirst=True)

    # ── users ────────────────────────────────────────────────────────────────
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("role", _userrole, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_login", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    # ── automotive_assets ────────────────────────────────────────────────────
    op.create_table(
        "automotive_assets",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("category", _assetcategory, nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("safety_relevance", _safetyrelevance, nullable=False),
        sa.Column("parent_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["parent_id"], ["automotive_assets.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    # ── asset_connections ────────────────────────────────────────────────────
    op.create_table(
        "asset_connections",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source_asset_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("target_asset_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("connection_type", _connectiontype, nullable=False),
        sa.Column("bidirectional", sa.Boolean, nullable=False),
        sa.ForeignKeyConstraint(["source_asset_id"], ["automotive_assets.id"]),
        sa.ForeignKeyConstraint(["target_asset_id"], ["automotive_assets.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    # ── normalized_threats ───────────────────────────────────────────────────
    op.create_table(
        "normalized_threats",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("cve_id", sa.String(50), nullable=True),
        sa.Column("source", _threatsource, nullable=False),
        sa.Column("source_id", sa.String(100), nullable=False),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("cvss_score", sa.Float, nullable=True),
        sa.Column("cvss_vector", sa.String(200), nullable=True),
        sa.Column("cwe_id", sa.String(50), nullable=True),
        sa.Column("cpe_list", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_modified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("references", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("raw_data", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("content_hash", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("content_hash"),
    )
    op.create_index("ix_normalized_threats_cve_id", "normalized_threats", ["cve_id"])
    op.create_index(
        "ix_threat_fulltext",
        "normalized_threats",
        ["title", "description"],
        postgresql_using="gin",
    )

    # ── collection_runs ──────────────────────────────────────────────────────
    op.create_table(
        "collection_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source", _threatsource, nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("records_collected", sa.Integer, nullable=False),
        sa.Column("records_new", sa.Integer, nullable=False),
        sa.Column("records_updated", sa.Integer, nullable=False),
        sa.Column("status", _collectionstatus, nullable=False),
        sa.Column("error_log", sa.Text, nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )

    # ── enrichments ──────────────────────────────────────────────────────────
    op.create_table(
        "enrichments",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("threat_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("exploit_maturity", _exploitmaturity, nullable=False),
        sa.Column("automotive_attack_vector", _automotiveattackvector, nullable=True),
        sa.Column("automotive_context", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("enriched_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["threat_id"], ["normalized_threats.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("threat_id"),
    )

    # ── threat_asset_mappings ─────────────────────────────────────────────────
    op.create_table(
        "threat_asset_mappings",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("threat_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("asset_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("mapping_confidence", sa.Float, nullable=False),
        sa.Column("mapping_method", _mappingmethod, nullable=False),
        sa.ForeignKeyConstraint(["asset_id"], ["automotive_assets.id"]),
        sa.ForeignKeyConstraint(["threat_id"], ["normalized_threats.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_threat_asset_mapping_composite",
        "threat_asset_mappings",
        ["threat_id", "asset_id"],
    )

    # ── tara_assessments ─────────────────────────────────────────────────────
    op.create_table(
        "tara_assessments",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("threat_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("impact_safety", sa.Integer, nullable=False),
        sa.Column("impact_financial", sa.Integer, nullable=False),
        sa.Column("impact_operational", sa.Integer, nullable=False),
        sa.Column("impact_privacy", sa.Integer, nullable=False),
        sa.Column("feasibility_time", sa.Integer, nullable=False),
        sa.Column("feasibility_expertise", sa.Integer, nullable=False),
        sa.Column("feasibility_knowledge", sa.Integer, nullable=False),
        sa.Column("feasibility_opportunity", sa.Integer, nullable=False),
        sa.Column("risk_level", sa.Integer, nullable=False),
        sa.Column("justification", sa.Text, nullable=True),
        sa.Column("composite_score", sa.Float, nullable=True),
        sa.Column("assessed_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("assessed_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["assessed_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["threat_id"], ["normalized_threats.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_tara_assessments_risk_level", "tara_assessments", ["risk_level"])

    # ── r155_mappings ────────────────────────────────────────────────────────
    op.create_table(
        "r155_mappings",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("threat_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("annex5_category", _annex5category, nullable=False),
        sa.Column("annex5_threat_id", sa.String(20), nullable=False),
        sa.Column("mitigation_status", _mitigationstatus, nullable=False),
        sa.Column("mitigation_notes", sa.Text, nullable=True),
        sa.ForeignKeyConstraint(["threat_id"], ["normalized_threats.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    # ── attack_paths ─────────────────────────────────────────────────────────
    op.create_table(
        "attack_paths",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("threat_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("entry_point_asset_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("target_asset_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("path", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("path_depth", sa.Integer, nullable=False),
        sa.Column("computed_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["entry_point_asset_id"], ["automotive_assets.id"]),
        sa.ForeignKeyConstraint(["target_asset_id"], ["automotive_assets.id"]),
        sa.ForeignKeyConstraint(["threat_id"], ["normalized_threats.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    # ── alert_rules ──────────────────────────────────────────────────────────
    op.create_table(
        "alert_rules",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("conditions", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("channels", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("enabled", sa.Boolean, nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("alert_rules")
    op.drop_table("attack_paths")
    op.drop_table("r155_mappings")
    op.drop_table("tara_assessments")
    op.drop_table("threat_asset_mappings")
    op.drop_table("enrichments")
    op.drop_table("collection_runs")
    op.drop_table("normalized_threats")
    op.drop_table("asset_connections")
    op.drop_table("automotive_assets")
    op.drop_table("users")

    for name in (
        "mitigationstatus", "annex5category", "mappingmethod",
        "automotiveattackvector", "exploitmaturity", "collectionstatus",
        "connectiontype", "safetyrelevance", "assetcategory", "threatsource", "userrole",
    ):
        op.execute(f"DROP TYPE IF EXISTS {name}")
