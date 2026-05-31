# Seed Data

This directory contains reference data loaded on first startup:

- **`r155_annex5.json`** — UNECE R155 Annex 5 threat categories (69 entries across 7 categories)
- **`automotive_assets.json`** — Reference vehicle architecture (~30 components with connections)
- **`cpe_taxonomy.json`** — CPE vendor/product → automotive asset category mappings (~100 entries)

## Loading

```bash
cd backend
python ../scripts/seed_db.py
```

Or via Docker:
```bash
docker compose exec atira-api python /app/../scripts/seed_db.py
```
