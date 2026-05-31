#!/usr/bin/env bash
# ============================================================
# ATIRA — GitHub Project Setup Script
# Usage: chmod +x setup_github.sh && ./setup_github.sh
# Prerequisites: gh cli authenticated (gh auth login)
# Run from inside the ATIRA repo directory
# ============================================================

set -euo pipefail

REPO=$(gh repo view --json nameWithOwner -q '.nameWithOwner' 2>/dev/null)
if [ -z "$REPO" ]; then
  echo "❌ Not inside a GitHub repo or gh not authenticated."
  echo "   Run 'gh auth login' first, then cd into your repo."
  exit 1
fi

echo "🚀 Setting up ATIRA project in: $REPO"
echo ""

# ============================================================
# 1. LABELS
# ============================================================
echo "📌 Creating labels..."

declare -A LABELS=(
  ["priority:critical"]="FF0000"
  ["priority:high"]="FF6600"
  ["priority:medium"]="FFAA00"
  ["priority:low"]="88BB55"
  ["type:infra"]="1D76DB"
  ["type:backend"]="5319E7"
  ["type:collector"]="0E8A16"
  ["type:enrichment"]="D93F0B"
  ["type:tara"]="B60205"
  ["type:compliance"]="FBCA04"
  ["type:frontend"]="1D8EDB"
  ["type:automation"]="C5DEF5"
  ["type:docs"]="BFD4F2"
  ["type:test"]="D4C5F9"
  ["layer:ingestion"]="D1FAE5"
  ["layer:enrichment"]="FEF3C7"
  ["layer:intelligence"]="FEE2E2"
  ["layer:automation"]="DBEAFE"
  ["layer:presentation"]="EDE9FE"
)

for label in "${!LABELS[@]}"; do
  color="${LABELS[$label]}"
  gh label create "$label" --color "$color" --force 2>/dev/null && \
    echo "  ✅ $label" || echo "  ⏭️  $label (exists)"
done

echo ""

# ============================================================
# 2. MILESTONES
# ============================================================
echo "🏁 Creating milestones..."

create_milestone() {
  local title="$1"
  local desc="$2"
  local due="$3"
  gh api repos/"$REPO"/milestones \
    --method POST \
    -f title="$title" \
    -f description="$desc" \
    -f due_on="${due}T23:59:59Z" \
    -f state="open" \
    --silent 2>/dev/null && echo "  ✅ $title" || echo "  ⏭️  $title (exists)"
}

# Calculate dates from today
TODAY=$(date +%s)
week_from_now() { date -d "@$(( TODAY + $1 * 604800 ))" +%Y-%m-%d 2>/dev/null || date -r $(( TODAY + $1 * 604800 )) +%Y-%m-%d; }

W1=$(week_from_now 1)
W3=$(week_from_now 3)
W5=$(week_from_now 5)
W8=$(week_from_now 8)
W9=$(week_from_now 9)

create_milestone "Sprint 0: Foundation"              "Repo structure, Docker skeleton, DB schema, CI pipeline"                    "$W1"
create_milestone "Sprint 1: Data Pipeline"           "All 5 collectors active, normalized data in DB, basic threat API"           "$W3"
create_milestone "Sprint 2: Intelligence Core"       "Enrichment pipeline, TARA engine, R155 mapping, risk scoring"              "$W5"
create_milestone "Sprint 3: Interface & Automation"  "React dashboard (all views), n8n workflows, PDF reports"                   "$W8"
create_milestone "Hardening Week"                    "Demo data, README, polish, v0.1.0 release — CV-ready"                     "$W9"

echo ""

# ============================================================
# 3. ISSUES
# ============================================================
echo "📝 Creating issues..."

create_issue() {
  local title="$1"
  local milestone="$2"
  local labels="$3"
  local body="$4"

  gh issue create \
    --title "$title" \
    --milestone "$milestone" \
    --label "$labels" \
    --body "$body" && \
    echo "  ✅ $title" || echo "  ❌ Failed: $title"

  sleep 0.5  # rate limit buffer
}

# ────────────────────────────────────────────
# SPRINT 0: Foundation (Week 1)
# ────────────────────────────────────────────

create_issue \
  "Repository Setup & Monorepo Structure" \
  "Sprint 0: Foundation" \
  "type:infra,priority:critical" \
  '## Description
Initialize the ATIRA monorepo with the complete directory structure. This is the skeleton that every other issue builds on.

## Tasks
- [ ] Initialize git repo with `.gitignore` (Python, Node, Docker, IDE files)
- [ ] Create full directory structure:
  - `backend/app/` — api, collectors, enrichment, tara, compliance, scoring, models, schemas, services, core, tasks
  - `frontend/src/` — components, pages, hooks, services, types
  - `infra/` — docker-compose, nginx config, env template
  - `n8n/workflows/`
  - `data/seed/` — r155_annex5.json, automotive_assets.json, cpe_taxonomy.json
  - `scripts/` — seed_db.py, demo_data.py
  - `docs/`
  - `.github/workflows/`
- [ ] Create placeholder `__init__.py` in all Python packages
- [ ] Add initial `README.md` with project title and "Under Construction" badge

## Acceptance Criteria
- `git clone` + directory tree matches spec
- All Python imports resolve without error (empty modules)

**Estimate:** 2h'

create_issue \
  "Docker Compose Development Stack" \
  "Sprint 0: Foundation" \
  "type:infra,priority:critical" \
  '## Description
Create the multi-container Docker Compose setup for the entire application.

## Tasks
- [ ] Create `backend/Dockerfile` (Python 3.12-slim, uvicorn with reload)
- [ ] Create `frontend/Dockerfile` (Node 20-alpine, nginx to serve build)
- [ ] Create `infra/docker-compose.yml` with services:
  - `atira-api` (port 8000, depends on db + redis)
  - `atira-db` (postgres:16-alpine, volume, healthcheck)
  - `atira-redis` (redis:7-alpine, healthcheck)
  - `atira-worker` (celery worker, same image as api)
  - `atira-beat` (celery beat, same image as api)
  - `atira-frontend` (React build + nginx, port 3000)
  - `atira-nginx` (reverse proxy, port 80)
- [ ] Create `infra/docker-compose.dev.yml` (volume mounts for hot reload)
- [ ] Create `infra/.env.example` with all required env vars
- [ ] Create `infra/nginx/nginx.conf` (route /api → backend, / → frontend)

## Acceptance Criteria
- `docker compose up` starts all containers without error
- `curl http://localhost/api/health` returns `{"status": "ok"}`
- `curl http://localhost` returns frontend placeholder
- `docker compose down -v` cleanly shuts everything down

**Estimate:** 3h'

create_issue \
  "PostgreSQL Schema & Migrations (Alembic)" \
  "Sprint 0: Foundation" \
  "type:backend,priority:critical,layer:ingestion" \
  '## Description
Implement the complete database schema using SQLAlchemy models and Alembic migrations. This is the data foundation for the entire application.

## Tasks
- [ ] Configure Alembic with async PostgreSQL driver (asyncpg)
- [ ] Create SQLAlchemy models:
  - **normalized_threat** — id (UUID), cve_id, source (enum), source_id, title, description, cvss_score, cvss_vector, cwe_id, cpe_list (JSONB), published_at, last_modified_at, references (JSONB), raw_data (JSONB), content_hash (unique)
  - **automotive_asset** — id, name, category (enum: ECU/TCU/IVI/ADAS/V2X/IVN/OBD/OTA/CLOUD/KEY), description, safety_relevance (enum: critical/high/medium/low), parent_id (self-ref)
  - **asset_connection** — id, source_asset_id, target_asset_id, connection_type (enum: can_bus/can_fd/automotive_ethernet/lin/flexray/wireless_bt/wifi/cellular/v2x/physical_usb/obd/debug), bidirectional
  - **threat_asset_mapping** — id, threat_id, asset_id, mapping_confidence (float), mapping_method (enum)
  - **enrichment** — id, threat_id (unique), exploit_maturity (enum: none/poc/functional/weaponized), automotive_attack_vector (enum), automotive_context (JSONB), enriched_at
  - **tara_assessment** — id, threat_id, impact_safety/financial/operational/privacy (0–3), feasibility_time/expertise/knowledge/opportunity (0–4), risk_level (1–5), justification, assessed_by, assessed_at
  - **r155_mapping** — id, threat_id, annex5_category (enum), annex5_threat_id, mitigation_status (enum), mitigation_notes
  - **attack_path** — id, threat_id, entry_point_asset_id, target_asset_id, path (JSONB), path_depth, computed_at
  - **collection_run** — id, source, started_at, completed_at, records_collected/new/updated, status, error_log
  - **user** — id, email (unique), password_hash, full_name, role (enum: analyst/manager/admin)
  - **alert_rule** — id, user_id, name, conditions (JSONB), channels (JSONB), enabled
- [ ] Create indexes: B-tree on cve_id, GIN on cpe_list, composite on threat_asset_mapping, full-text on title+description, B-tree on risk_level
- [ ] Generate initial Alembic migration
- [ ] Test: migration up + migration down works cleanly

## Acceptance Criteria
- `alembic upgrade head` creates all tables
- `alembic downgrade base` cleanly drops all tables
- All FK constraints, enums, and indexes verified

**Estimate:** 5h'

create_issue \
  "FastAPI Skeleton with Auth & Health" \
  "Sprint 0: Foundation" \
  "type:backend,priority:critical" \
  '## Description
Set up the FastAPI application foundation: configuration, dependency injection, JWT authentication, RBAC, and first endpoints.

## Tasks
- [ ] `app/core/config.py` — Pydantic Settings (DATABASE_URL, REDIS_URL, SECRET_KEY, NVD_API_KEY)
- [ ] `app/core/database.py` — async SQLAlchemy engine + sessionmaker + `get_db()` dependency
- [ ] `app/core/security.py`:
  - `create_access_token(user_id, role)` → JWT
  - `verify_token(token)` → payload
  - `hash_password` / `verify_password` via bcrypt
  - `get_current_user` dependency
  - `require_role(role)` dependency
- [ ] `POST /api/v1/auth/register` (admin-only)
- [ ] `POST /api/v1/auth/login` (returns JWT)
- [ ] `GET /api/v1/auth/me` (returns current user)
- [ ] `GET /api/v1/health` (DB + Redis connectivity check)
- [ ] `app/main.py` — FastAPI app with CORS, routers, lifespan
- [ ] Create initial admin user via seed script or env var

## Acceptance Criteria
- Login returns JWT, `/me` returns user, unauthenticated → 401, wrong role → 403
- Health returns 200 with DB + Redis status
- Swagger UI at `/api/v1/docs`

**Estimate:** 4h'

create_issue \
  "Celery + Redis Configuration" \
  "Sprint 0: Foundation" \
  "type:backend,type:infra,priority:critical" \
  '## Description
Configure Celery for async task execution and Celery Beat for scheduled collection.

## Tasks
- [ ] `app/core/celery_app.py` — Celery app with Redis broker, JSON serialization, acks_late, autodiscovery
- [ ] `app/tasks/collection_tasks.py` — placeholder tasks: collect_nvd, collect_nhtsa, collect_github_ghsa, collect_exploitdb, collect_cisa_kev
- [ ] Celery Beat schedule:
  - NVD: every 2 hours
  - NHTSA: daily at 06:00
  - GitHub GHSA: every 4 hours
  - ExploitDB: every 6 hours
  - CISA KEV: daily at 07:00
- [ ] Verify worker connects, Beat schedules fire

## Acceptance Criteria
- Worker starts and connects to Redis
- Beat starts and shows schedule in logs
- Manual `collect_nvd.delay()` executes placeholder task

**Estimate:** 2h'

create_issue \
  "Seed Data: R155 Annex 5, Asset Catalog, CPE Taxonomy" \
  "Sprint 0: Foundation" \
  "type:backend,priority:high,layer:enrichment" \
  '## Description
Create the static reference data: R155 Annex 5 (69 threats), vehicle architecture (~30 components + connections), CPE taxonomy (~100 vendor/product → asset mappings).

## Tasks
- [ ] `data/seed/r155_annex5.json` — all 69 R155 Annex 5 threat entries across 7 categories (source: UNECE R155 public PDF)
- [ ] `data/seed/automotive_assets.json` — reference vehicle architecture: ~30 components (Engine ECU, Brake ECU, ADAS, Gateway, TCU, IVI, CAN buses, OBD-II, Bluetooth, Wi-Fi, V2X, OTA, Cloud, Smart Key, etc.) with connections
- [ ] `data/seed/cpe_taxonomy.json` — ~100 CPE vendor/product → automotive asset category mappings (Bosch, Continental, Denso, Harman, NXP, Infineon, Qualcomm, NVIDIA, Intel/Mobileye, Aptiv, Visteon, QNX, Wind River, AUTOSAR vendors)
- [ ] `scripts/seed_db.py` — idempotent loader: reads JSONs, inserts assets + connections + R155 data
- [ ] Verify: ~30 assets, ~50+ connections, 69 R155 entries after seeding

## Acceptance Criteria
- `python scripts/seed_db.py` populates all data without errors
- Correct counts in all tables
- Re-running script does not create duplicates

**Estimate:** 4h'

create_issue \
  "GitHub Actions CI Pipeline" \
  "Sprint 0: Foundation" \
  "type:infra,priority:medium" \
  '## Description
Set up CI pipeline for automated linting, testing, and Docker build validation.

## Tasks
- [ ] `.github/workflows/ci.yml` — trigger on push to main/develop + all PRs
- [ ] Jobs: lint (ruff + eslint), test-backend (pytest + postgres service), test-frontend (vitest), build (docker compose build)
- [ ] Add `ruff.toml` for Python linting
- [ ] Add `backend/pyproject.toml` with pytest config

## Acceptance Criteria
- Push to `develop` triggers CI
- All jobs pass on clean codebase

**Estimate:** 2h'

# ────────────────────────────────────────────
# SPRINT 1: Data Pipeline (Weeks 2–3)
# ────────────────────────────────────────────

create_issue \
  "NVD Collector (Primary CVE Source)" \
  "Sprint 1: Data Pipeline" \
  "type:collector,priority:critical,layer:ingestion" \
  '## Description
Implement the NVD API 2.0 collector — ATIRA'\''s primary data source. Handles pagination, rate limiting, automotive filtering, normalization, and deduplication.

## Tasks
- [ ] `app/collectors/base.py` — abstract BaseCollector:
  - `async collect()`, `async fetch_page(params)`, `normalize(raw) → NormalizedThreat`, `async deduplicate(threat) → bool`, `async save(threat)`, `async log_run(stats)`
  - Built-in: exponential backoff, token bucket rate limiter, request timeout
- [ ] `app/collectors/nvd_collector.py`:
  - Endpoint: `https://services.nvd.nist.gov/rest/json/cves/2.0`
  - Modes: incremental (lastModStartDate since last run) + full (admin-triggered)
  - Pagination: startIndex, 2000/page
  - Rate limit: 5 req/30s (no key) or 50 req/30s (with key)
  - Automotive filter: keywordSearch + post-fetch CPE vendor matching
  - Keywords: "automotive", "vehicle", "ecu", "infotainment", "telematics", "can bus", "adas", "v2x", "obd", "ota update" + vendor names
  - Normalize: CVSS v3.1 (fallback v3.0, v2.0), CPE strings, primary CWE
  - Dedup: SHA-256 of `"{cve_id}:nvd"`
- [ ] Update `collect_nvd` Celery task to use real collector

## Acceptance Criteria
- Fetches real CVEs from NVD, 50+ automotive-relevant on first run
- Incremental mode only fetches new/modified
- Duplicates skipped, collection_runs table populated
- No 403 errors (rate limiting works)

**Estimate:** 6h'

create_issue \
  "NHTSA Recalls Collector" \
  "Sprint 1: Data Pipeline" \
  "type:collector,priority:high,layer:ingestion" \
  '## Description
Collect vehicle recall data from NHTSA, filtering for cybersecurity-relevant recalls.

## Tasks
- [ ] `app/collectors/nhtsa_collector.py`:
  - API: `https://api.nhtsa.gov/recalls/recallsByVehicle` + bulk FLAT_RCL.zip for history
  - Cybersecurity keyword filter on description + component: "software", "cyber", "remote", "electronic control", "firmware", "update", "unauthorized", "hack", "vulnerability", "OTA", "connected", "infotainment", "telematics"
  - Normalize → NormalizedThreat (source: "nhtsa", cve_id: NULL, source_id: campaign number)
  - Dedup: `"{campaign_number}:nhtsa"`

## Acceptance Criteria
- 20+ cybersecurity-relevant recalls ingested from historical data
- Non-cyber recalls correctly filtered out
- Make/model/year in raw_data

**Estimate:** 4h'

create_issue \
  "GitHub Security Advisories Collector" \
  "Sprint 1: Data Pipeline" \
  "type:collector,priority:high,layer:ingestion" \
  '## Description
Collect security advisories from GitHub'\''s Global Advisory Database targeting automotive OSS projects.

## Tasks
- [ ] `app/collectors/github_ghsa_collector.py`:
  - Endpoint: `https://api.github.com/advisories`
  - Target repos: ApolloAuto/apollo, commaai/openpilot, eclipse-zenoh/zenoh, COVESA/vsomeip, linux-can/can-utils, ros2/*, autowarefoundation/autoware, eclipse-kuksa/*
  - Auth: optional GitHub token for rate limits
  - Normalize: source "github_ghsa", CVE cross-ref, GHSA severity → CVSS
  - Pagination: Link header

## Acceptance Criteria
- Advisories from target repos collected
- CVE cross-reference populated when available
- Rate limit respected

**Estimate:** 4h'

create_issue \
  "ExploitDB + PoC-in-GitHub Collector" \
  "Sprint 1: Data Pipeline" \
  "type:collector,priority:high,layer:ingestion" \
  '## Description
Track exploit availability by querying ExploitDB mirror and nomi-sec/PoC-in-GitHub. This enriches existing threats, not creates new ones.

## Tasks
- [ ] `app/collectors/exploit_collector.py`:
  - **ExploitDB:** clone/pull `gitlab.com/exploit-database/exploitdb`, parse `files_exploits.csv` → CVE-to-exploit mapping
  - **PoC-in-GitHub:** clone/pull `github.com/nomi-sec/PoC-in-GitHub`, parse `YYYY/CVE-YYYY-NNNNN.json` → CVE-to-PoC mapping
  - Storage: staging table or direct enrichment lookup
  - Mode: full resync each run (repos are small)

## Acceptance Criteria
- ExploitDB CSV parsed and indexed by CVE ID
- PoC-in-GitHub parsed and indexed by CVE ID
- Lookup by CVE returns exploit availability

**Estimate:** 4h'

create_issue \
  "CISA KEV Collector" \
  "Sprint 1: Data Pipeline" \
  "type:collector,priority:high,layer:ingestion" \
  '## Description
Collect the CISA Known Exploited Vulnerabilities catalog — the definitive list of actively exploited CVEs.

## Tasks
- [ ] `app/collectors/cisa_kev_collector.py`:
  - Endpoint: `https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json`
  - Full JSON download each run (~1100 entries)
  - Parse: CVE ID, vendor, product, name, date added, due date
  - No automotive filter (small dataset, all stored)

## Acceptance Criteria
- Full KEV catalog downloaded and parsed
- CVE IDs indexed for fast lookup

**Estimate:** 2h'

create_issue \
  "Threat List API Endpoint" \
  "Sprint 1: Data Pipeline" \
  "type:backend,priority:high" \
  '## Description
First real data-serving endpoint. Lists all normalized threats with filtering, sorting, pagination.

## Tasks
- [ ] `app/schemas/threat.py` — ThreatResponse, ThreatListResponse, ThreatFilterParams
- [ ] `app/services/threat_service.py` — list_threats, get_threat, search_threats
- [ ] `GET /api/v1/threats` — filterable list (source, cvss range, date range, search)
- [ ] `GET /api/v1/threats/{id}` — detail view
- [ ] `GET /api/v1/threats/search?q=...` — full-text search
- [ ] Pagination (offset-based, page_size=20 default)

## Acceptance Criteria
- Returns real collected data, filtering works, search works
- Response time < 200ms for default query

**Estimate:** 3h'

create_issue \
  "Collection Admin Endpoints" \
  "Sprint 1: Data Pipeline" \
  "type:backend,priority:medium" \
  '## Tasks
- [ ] `GET /api/v1/admin/collection-runs` — list recent runs with stats
- [ ] `POST /api/v1/admin/collect/{source}` — manually trigger collection (admin only)
- [ ] `GET /api/v1/admin/health` — DB row counts, last collection times, Redis queue depth

## Acceptance Criteria
- Collection runs visible with success/failure counts
- Manual trigger starts Celery task

**Estimate:** 2h'

# ────────────────────────────────────────────
# SPRINT 2: Intelligence Core (Weeks 4–5)
# ────────────────────────────────────────────

create_issue \
  "CPE → Automotive Asset Mapping Engine" \
  "Sprint 2: Intelligence Core" \
  "type:enrichment,priority:critical,layer:enrichment" \
  '## Description
Build the engine that maps CVE CPE strings to automotive asset categories. Core differentiator of ATIRA.

## Tasks
- [ ] `app/enrichment/cpe_mapper.py`:
  - Load CPE taxonomy from seed data
  - Pipeline: exact vendor match → product pattern match → keyword match → generic CWE/CVSS classification
  - Output: ThreatAssetMapping with confidence scores
  - Handles multi-mapping (one CVE → multiple assets)
  - Batch mode (all un-mapped) + single mode (real-time)
- [ ] Logging: mapping method and confidence tracked

## Acceptance Criteria
- 80%+ of automotive-relevant CVEs mapped to asset categories
- Confidence scores differentiate match quality
- Manual review of 20 random mappings > 75% accuracy

**Estimate:** 5h'

create_issue \
  "Attack Vector Classification" \
  "Sprint 2: Intelligence Core" \
  "type:enrichment,priority:high,layer:enrichment" \
  '## Tasks
- [ ] `app/enrichment/attack_vector_classifier.py`:
  - Input: CVSS vector + CWE + mapped asset
  - Rules: AV:N + TCU/CLOUD/OTA → network_remote, AV:A + V2X/IVN → vehicle_adjacent, AV:L + ECU/IVI → local_wired, AV:P + OBD/KEY → physical
  - Store in enrichment.automotive_attack_vector

## Acceptance Criteria
- All enriched threats have classification
- Classification contextually correct for automotive

**Estimate:** 3h'

create_issue \
  "Exploit Maturity Aggregator" \
  "Sprint 2: Intelligence Core" \
  "type:enrichment,priority:high,layer:enrichment" \
  '## Tasks
- [ ] `app/enrichment/exploit_maturity.py`:
  - Check order: CISA KEV → weaponized, ExploitDB verified → functional, ExploitDB unverified / PoC-in-GitHub (10+ stars) → poc, PoC-in-GitHub (< 10 stars) → poc (lower conf), else → none
  - Take highest maturity across all sources
  - Store in enrichment.exploit_maturity

## Acceptance Criteria
- Every CVE-bearing threat has maturity assessment
- CISA KEV entries always `weaponized`

**Estimate:** 3h'

create_issue \
  "Enrichment Pipeline Orchestrator" \
  "Sprint 2: Intelligence Core" \
  "type:enrichment,priority:critical,layer:enrichment" \
  '## Description
Orchestrate CPE mapping + attack vector + exploit maturity into a single pipeline.

## Tasks
- [ ] `app/enrichment/pipeline.py` — `enrich_threat(threat_id)` runs all 3 steps, stores results, handles per-step errors
- [ ] `app/tasks/enrichment_tasks.py` — `enrich_new_threats` (batch) + `re_enrich_threat(id)` (single)
- [ ] Celery Beat: enrich_new_threats every hour
- [ ] `POST /api/v1/enrichment/run` — admin trigger
- [ ] `GET /api/v1/threats/{id}/enrichment` — view enrichment results

## Acceptance Criteria
- New threats enriched within 1 hour of collection
- Failed enrichments logged, don'\''t block others
- Re-enrichment endpoint works

**Estimate:** 3h'

create_issue \
  "TARA Engine: Asset Graph & Attack Path Analysis" \
  "Sprint 2: Intelligence Core" \
  "type:tara,priority:critical,layer:intelligence" \
  '## Description
Graph-based attack path analysis. Given a threat mapped to an asset, trace all paths from external entry points through the vehicle architecture.

## Tasks
- [ ] `app/tara/asset_graph.py`:
  - Load assets + connections into in-memory adjacency list
  - `get_external_interfaces()` → TCU, IVI bluetooth, V2X, OBD, USB
  - `get_safety_critical_assets()` → safety_relevance="critical"
  - `find_paths(source, target, max_depth=6)` → BFS
  - `find_attack_paths_for_threat(threat_id)` → paths FROM external TO asset + FROM asset TO critical
- [ ] `app/tara/path_analyzer.py`:
  - path_depth_score = 1.0 / depth
  - path_exposure_score = weighted by connection types (wireless > wired > physical)
  - Deduplication: skip subsets of longer paths
- [ ] `GET /api/v1/tara/attack-paths/{threat_id}`
- [ ] `GET /api/v1/assets/graph` → D3-compatible JSON (nodes + links)

## Acceptance Criteria
- Attack paths computed for enriched threats with asset mappings
- Paths traverse realistic vehicle topology
- D3-compatible JSON output
- Bidirectional/unidirectional connections respected

**Estimate:** 6h'

create_issue \
  "TARA Engine: Impact × Feasibility Scoring" \
  "Sprint 2: Intelligence Core" \
  "type:tara,priority:critical,layer:intelligence" \
  '## Description
Implement ISO 21434 risk determination via Impact × Feasibility matrix.

## Tasks
- [ ] `app/tara/impact_assessor.py`:
  - Safety (S0–S3): from asset safety_relevance
  - Financial (F0–F3): from asset category (CLOUD=F3, ECU=F2, IVI=F1)
  - Operational (O0–O3): from asset category (ADAS=O3, ECU=O2, IVI=O1)
  - Privacy (P0–P3): from data exposure (TCU/CLOUD=P3, IVI=P2)
  - Overall = max(S, F, O, P)
- [ ] `app/tara/feasibility_assessor.py`:
  - Elapsed time: CVSS complexity + exploit maturity
  - Specialist expertise: CVSS privileges + complexity
  - Knowledge of target: CWE type + public PoC
  - Window of opportunity: CVSS user interaction + attack vector
- [ ] `app/tara/risk_calculator.py` — 5×5 matrix → Risk Level 1–5 + justification text
- [ ] API: `GET /api/v1/tara/assessments`, `POST /api/v1/tara/assess/{threat_id}`, `PUT /api/v1/tara/assessments/{id}` (manual override)

## Acceptance Criteria
- All enriched threats have TARA assessments
- Risk levels 1–5 distributed realistically
- Manual override persists

**Estimate:** 5h'

create_issue \
  "R155 Annex 5 Mapping Classifier" \
  "Sprint 2: Intelligence Core" \
  "type:compliance,priority:high,layer:intelligence" \
  '## Tasks
- [ ] `app/compliance/r155_mapper.py`:
  - Rule-based: CWE → R155 category, attack vector → category, asset → category
  - Output: R155 Annex 5 threat ID(s) per threat, with confidence
- [ ] `GET /api/v1/compliance/r155/status` — X of 69 covered
- [ ] `GET /api/v1/compliance/r155/gaps` — uncovered vectors
- [ ] `GET /api/v1/compliance/r155/category/{category}` — threats per category

## Acceptance Criteria
- 50+ of 69 threat vectors covered, all 7 categories represented
- Gap analysis correct

**Estimate:** 4h'

create_issue \
  "Composite Risk Scoring Engine" \
  "Sprint 2: Intelligence Core" \
  "type:tara,priority:high,layer:intelligence" \
  '## Tasks
- [ ] `app/scoring/risk_scorer.py`:
  - Formula: `(CVSS × 0.30) + (AssetCriticality × 0.25) + (ExploitMaturity × 0.20) + (AttackPathDepth × 0.15) + (R155Relevance × 0.10)`
  - All inputs normalized to 0.0–1.0
  - Bucket: Level 1–5
- [ ] `GET /api/v1/dashboard/stats` — totals by risk level, source, asset category, top 10 highest-risk

## Acceptance Criteria
- Every threat has composite score, realistic distribution
- Dashboard stats endpoint returns aggregated data

**Estimate:** 3h'

# ────────────────────────────────────────────
# SPRINT 3: Interface & Automation (Weeks 6–8)
# ────────────────────────────────────────────

create_issue \
  "React Project Setup & Layout Shell" \
  "Sprint 3: Interface & Automation" \
  "type:frontend,priority:critical,layer:presentation" \
  '## Tasks
- [ ] React 18 + TypeScript + Vite in `frontend/`
- [ ] Dependencies: react-router-dom, axios, recharts, d3, tailwindcss, lucide-react, @tanstack/react-query
- [ ] Layout: collapsible sidebar (Threat Feed, Heatmap, Attack Paths, TARA Matrix, Compliance, Trends, Reports, Admin), top bar (logo, search, user menu)
- [ ] Dark theme with navy/blue accent palette
- [ ] Auth flow: login page, JWT storage, axios interceptor
- [ ] API service layer + TypeScript types matching backend schemas

## Acceptance Criteria
- Login with real backend, navigation works, responsive (1280px+)

**Estimate:** 3h'

create_issue \
  "Dashboard: Threat Feed View" \
  "Sprint 3: Interface & Automation" \
  "type:frontend,priority:critical,layer:presentation" \
  '## Description
Primary view — filterable, sortable table of all threats with real-time data.

## Tasks
- [ ] Table columns: Risk Level (badge), CVE ID, Title, Source (icon), CVSS, Asset Category, Exploit Status, Published Date
- [ ] Filters: source (multi-select), risk level, date range, asset category, exploit maturity, search
- [ ] Sort by any column
- [ ] Pagination
- [ ] Row click → detail slide-over: description, CVSS breakdown, enrichment, TARA, R155 mapping, attack paths, references
- [ ] Auto-refresh every 60s

## Acceptance Criteria
- Real data rendered, filtering/sorting works, detail panel shows enrichment
- Page loads < 2s

**Estimate:** 5h'

create_issue \
  "Dashboard: Risk Heatmap" \
  "Sprint 3: Interface & Automation" \
  "type:frontend,priority:high,layer:presentation" \
  '## Tasks
- [ ] Heatmap: X = R155 categories (7), Y = asset categories (10)
- [ ] Cell color = aggregated risk level (green→yellow→orange→red→dark red)
- [ ] Tooltip: threat count, highest risk, most recent
- [ ] Click cell → filtered threat feed

## Acceptance Criteria
- Real data, correct colors, click-through works

**Estimate:** 4h'

create_issue \
  "Dashboard: Attack Path Visualizer" \
  "Sprint 3: Interface & Automation" \
  "type:frontend,priority:high,layer:presentation" \
  '## Description
D3.js interactive graph visualization of vehicle architecture and attack paths.

## Tasks
- [ ] Force-directed graph: nodes = assets (shaped by category), edges = connections (styled by type)
- [ ] Threat selection → highlight attack paths in red
- [ ] Node tooltip: name, category, safety relevance, threat count
- [ ] Zoom, pan, drag
- [ ] Legend for shapes and edge styles
- [ ] Dropdown to select threat

## Acceptance Criteria
- ~30 nodes rendered, attack paths highlighted, smooth interaction
- Visually impressive for portfolio screenshots

**Estimate:** 6h'

create_issue \
  "Dashboard: TARA Matrix View" \
  "Sprint 3: Interface & Automation" \
  "type:frontend,priority:high,layer:presentation" \
  '## Tasks
- [ ] 5×5 Impact × Feasibility grid, cells show threat count, color gradient
- [ ] Click cell → threat list at that risk level
- [ ] Individual threat: editable Impact/Feasibility sliders + justification field
- [ ] Save → PUT /api/v1/tara/assessments/{id}

## Acceptance Criteria
- Real data, manual override saves and persists, risk recalculates

**Estimate:** 4h'

create_issue \
  "Dashboard: Compliance Tracker" \
  "Sprint 3: Interface & Automation" \
  "type:frontend,priority:high,layer:presentation" \
  '## Tasks
- [ ] 7 R155 category cards with coverage % (X of Y vectors assessed)
- [ ] Overall progress bar (X of 69)
- [ ] Drill-down: click category → list of vectors with status, linked threats, notes
- [ ] Gap highlight: unassessed vectors prominent

## Acceptance Criteria
- Real compliance data, percentages correct, gaps visible

**Estimate:** 4h'

create_issue \
  "Dashboard: Trend Analytics" \
  "Sprint 3: Interface & Automation" \
  "type:frontend,priority:medium,layer:presentation" \
  '## Tasks
- [ ] Recharts line chart: new threats per week (12 weeks)
- [ ] Bar chart: threats by asset category
- [ ] Bar chart: top 10 CWE types
- [ ] Pie chart: risk level distribution
- [ ] Date range selector
- [ ] Backend: `GET /api/v1/dashboard/trends?period=weekly&range=12w`

## Acceptance Criteria
- Charts render with real data, date filter works

**Estimate:** 3h'

create_issue \
  "n8n Workflow Setup" \
  "Sprint 3: Interface & Automation" \
  "type:automation,priority:high,layer:automation" \
  '## Tasks
- [ ] Add `atira-n8n` to Docker Compose with persistent storage
- [ ] Workflows:
  1. **Critical Alert:** webhook trigger → risk_level >= 4 → Slack/email
  2. **Daily Digest:** cron 08:00 → GET /dashboard/stats → format → Slack/email
  3. **Source Health Monitor:** cron */30 → GET /admin/health → alert on failure
- [ ] Export workflow JSONs to `n8n/workflows/`
- [ ] Backend: `POST /api/v1/webhooks/n8n/new-threat` — called by enrichment pipeline

## Acceptance Criteria
- n8n accessible, critical alert fires, health monitor works, workflows exportable

**Estimate:** 4h'

create_issue \
  "PDF Report Generation" \
  "Sprint 3: Interface & Automation" \
  "type:backend,priority:medium,layer:presentation" \
  '## Tasks
- [ ] Install WeasyPrint in backend container
- [ ] Jinja2 + HTML/CSS → PDF templates:
  1. **TARA Report:** summary, threat list, Impact×Feasibility matrices, attack paths, R155 mapping
  2. **Compliance Status:** R155 coverage, gap analysis, action items
  3. **Periodic Summary:** date range, new threats, risk distribution, trends
- [ ] `POST /api/v1/reports/generate` (type, date_range, filters)
- [ ] `GET /api/v1/reports/{id}/download` → PDF file

## Acceptance Criteria
- TARA PDF with real data, professional formatting, opens in standard readers

**Estimate:** 4h'

# ────────────────────────────────────────────
# HARDENING WEEK (Week 9)
# ────────────────────────────────────────────

create_issue \
  "Demo Data Seeder" \
  "Hardening Week" \
  "type:backend,priority:critical,type:docs" \
  '## Description
Script that populates ATIRA with realistic demo data for portfolio presentation. Fresh clone → fully populated dashboard.

## Tasks
- [ ] `scripts/demo_data.py`:
  - 100+ threat records (mix of real CVEs + synthetic automotive threats)
  - Enrichment for all, TARA assessments across risk levels, R155 mappings (all 7 categories)
  - Attack paths for high-risk threats
  - 3 months of historical data for trend charts
- [ ] Docker Compose optional init: `docker compose --profile demo up`

## Acceptance Criteria
- All 7 dashboard views show meaningful data with zero manual steps
- 3 months of trends, heatmap coverage across multiple cells

**Estimate:** 3h'

create_issue \
  "README & Documentation" \
  "Hardening Week" \
  "type:docs,priority:critical" \
  '## Tasks
- [ ] `README.md`:
  - Badges (build, license, Docker)
  - Hero screenshot of dashboard
  - Quick Start: clone → `docker compose --profile demo up` → open browser
  - Architecture diagram (mermaid or image)
  - Tech stack with logos
  - Features with screenshot per view
  - API docs link
  - Data sources with links
  - ISO 21434 / UNECE R155 background
  - "Why This Matters" section
  - Dev setup, project structure, contributing, license (MIT)
- [ ] `docs/ARCHITECTURE.md` — detailed architecture
- [ ] `docs/API.md` — curl examples
- [ ] At least 5 dashboard screenshots

## Acceptance Criteria
- README renders beautifully on GitHub
- Quick start works in < 5 min
- Screenshots show professional, populated dashboard

**Estimate:** 4h'

create_issue \
  "Production Docker Compose & Polish" \
  "Hardening Week" \
  "type:infra,priority:high" \
  '## Tasks
- [ ] Resource limits + healthchecks on all containers
- [ ] Restart policies (unless-stopped), non-root users
- [ ] Nginx: security headers, gzip, error pages
- [ ] Backend: structured JSON logging, request ID tracking
- [ ] Frontend: production build optimization, error boundaries
- [ ] `.env.production.example`

## Acceptance Criteria
- All services healthy within 60s, no restarts in 10-min test

**Estimate:** 3h'

create_issue \
  "Final Testing & CV Readiness Check" \
  "Hardening Week" \
  "type:test,priority:critical" \
  '## Description
End-to-end verification and release.

## Tasks
- [ ] Fresh clone → docker compose up → verify all views
- [ ] CV checklist:
  - [ ] GitHub repo is public
  - [ ] README polished with screenshots
  - [ ] Docker Compose starts without errors
  - [ ] At least NVD collector runs successfully
  - [ ] Dashboard shows real data
  - [ ] All dashboard views functional
  - [ ] API docs at /api/v1/docs
- [ ] Fix any E2E issues
- [ ] Tag release: `v0.1.0`
- [ ] GitHub topics: automotive-cybersecurity, threat-intelligence, iso-21434, unece-r155, tara, vulnerability-management, fastapi, react, docker

## Acceptance Criteria
- All CV criteria met, fresh clone → working demo < 5 min
- Tagged v0.1.0 on GitHub

**Estimate:** 3h'

# ────────────────────────────────────────────
echo ""
echo "============================================"
echo "✅ ATIRA GitHub project setup complete!"
echo "============================================"
echo ""
echo "Summary:"
gh issue list --limit 100 --json number,title,milestone --template '{{range .}}#{{.number}} [{{.milestone.title}}] {{.title}}{{"\n"}}{{end}}'
echo ""
echo "Milestones:"
gh api repos/"$REPO"/milestones --jq '.[] | "  \(.title) — due \(.due_on[:10])"'
echo ""
echo "🚀 Start with: gh issue list --milestone 'Sprint 0: Foundation'"
