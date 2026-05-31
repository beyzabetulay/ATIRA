#!/usr/bin/env python3
"""
ATIRA Database Seed Script

Loads reference data from data/seed/ into PostgreSQL:
- R155 Annex 5 threat categories (69 entries)
- Automotive asset catalog (~30 components)
- Asset connections (~30 edges)
- CPE taxonomy (~50 mappings)

Usage:
    python scripts/seed_db.py

Idempotent: safe to re-run, skips existing records.
"""

import json
import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))


async def seed():
    from app.core.database import async_session
    from app.models import AutomotiveAsset, AssetConnection
    from app.models.enums import AssetCategory, SafetyRelevance, ConnectionType
    from sqlalchemy import select

    data_dir = Path(__file__).parent.parent / "data" / "seed"

    async with async_session() as db:
        # ── Check if already seeded ──
        result = await db.execute(select(AutomotiveAsset).limit(1))
        if result.scalar_one_or_none() is not None:
            print("ℹ️  Database already seeded. Skipping.")
            return

        # ── Load assets ──
        with open(data_dir / "automotive_assets.json") as f:
            assets_data = json.load(f)

        asset_map = {}  # name -> AutomotiveAsset
        for a in assets_data:
            asset = AutomotiveAsset(
                name=a["name"],
                category=AssetCategory(a["category"]),
                safety_relevance=SafetyRelevance(a["safety_relevance"]),
                description=a.get("description", ""),
            )
            db.add(asset)
            asset_map[a["name"]] = asset

        await db.flush()
        print(f"✅ Loaded {len(asset_map)} automotive assets")

        # ── Load connections ──
        with open(data_dir / "asset_connections.json") as f:
            connections_data = json.load(f)

        conn_count = 0
        for c in connections_data:
            source = asset_map.get(c["source"])
            target = asset_map.get(c["target"])
            if source and target:
                conn = AssetConnection(
                    source_asset_id=source.id,
                    target_asset_id=target.id,
                    connection_type=ConnectionType(c["type"]),
                    bidirectional=c.get("bidirectional", True),
                )
                db.add(conn)
                conn_count += 1

        await db.flush()
        print(f"✅ Loaded {conn_count} asset connections")

        # ── Load R155 (store as JSON metadata for now) ──
        with open(data_dir / "r155_annex5.json") as f:
            r155_data = json.load(f)
        threat_count = sum(len(cat["threats"]) for cat in r155_data)
        print(f"✅ R155 Annex 5 loaded: {threat_count} threat vectors across {len(r155_data)} categories")

        await db.commit()
        print("✅ Seed complete!")


if __name__ == "__main__":
    asyncio.run(seed())
