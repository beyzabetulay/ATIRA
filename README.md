<p align="center">
  <img src="docs/logo.svg" alt="ATIRA Logo" width="80" />
</p>

<h1 align="center">ATIRA</h1>
<h3 align="center">Automotive Threat Intelligence & Risk Assessment Platform</h3>

<p align="center">
  <a href="#"><img src="https://img.shields.io/badge/status-in%20development-yellow" alt="Status" /></a>
  <a href="#"><img src="https://img.shields.io/badge/python-3.12-blue" alt="Python" /></a>
  <a href="#"><img src="https://img.shields.io/badge/react-18-61DAFB" alt="React" /></a>
  <a href="#"><img src="https://img.shields.io/badge/docker-compose-2496ED" alt="Docker" /></a>
  <a href="#"><img src="https://img.shields.io/badge/ISO-21434-green" alt="ISO 21434" /></a>
  <a href="#"><img src="https://img.shields.io/badge/UNECE-R155-green" alt="R155" /></a>
</p>

<p align="center">
  End-to-end cybersecurity intelligence platform for the automotive sector.<br/>
  Implements ISO/SAE 21434 TARA methodology with UNECE R155 compliance mapping.
</p>

---

## What is ATIRA?

ATIRA continuously collects vulnerability data from multiple open-source intelligence feeds (NVD, NHTSA, GitHub, ExploitDB, CISA KEV), enriches it with automotive-specific context, performs automated threat analysis and risk assessment following **ISO/SAE 21434**, and maps findings to **UNECE R155 Annex 5** compliance requirements.

> Most automotive companies currently manage TARA processes using spreadsheets. ATIRA automates this with continuous, data-driven threat intelligence.

## Architecture

```
┌──────────────────────────────────────────────────────────┐
│  Layer 5: Presentation — React Dashboard + PDF Reports   │
├──────────────────────────────────────────────────────────┤
│  Layer 4: Automation — n8n Workflow Orchestration         │
├──────────────────────────────────────────────────────────┤
│  Layer 3: Intelligence — TARA Engine + Risk Scoring      │
├──────────────────────────────────────────────────────────┤
│  Layer 2: Enrichment — CPE Mapping + Exploit Tracking    │
├──────────────────────────────────────────────────────────┤
│  Layer 1: Ingestion — NVD + NHTSA + GitHub + CISA KEV   │
└──────────────────────────────────────────────────────────┘
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend API | Python 3.12, FastAPI, SQLAlchemy 2.0 |
| Database | PostgreSQL 16 |
| Cache & Queue | Redis 7, Celery 5 |
| Frontend | React 18, TypeScript, Recharts, D3.js, Tailwind CSS |
| Automation | n8n (self-hosted) |
| Deployment | Docker Compose, Nginx |
| CI/CD | GitHub Actions |

## Quick Start

```bash
# Clone
git clone https://github.com/YOUR_USERNAME/atira.git
cd atira

# Configure
cp infra/.env.example infra/.env
# Edit infra/.env with your settings (optional: add NVD_API_KEY)

# Start
cd infra
docker compose up -d

# Verify
curl http://localhost/api/v1/health
```

**Default login:** `admin@atira.local` / `admin`

**API Docs:** [http://localhost/api/v1/docs](http://localhost/api/v1/docs)

## Data Sources

| Source | Type | Access |
|--------|------|--------|
| [NVD API 2.0](https://nvd.nist.gov/developers) | CVE records, CVSS, CPE | Free, no auth |
| [NHTSA API](https://www.nhtsa.gov/nhtsa-datasets-and-apis) | Vehicle recalls & complaints | Free, no auth |
| [GitHub Security Advisories](https://github.com/advisories) | OSS vulnerability advisories | Free |
| [ExploitDB](https://www.exploit-db.com/) | Exploit availability | Free |
| [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) | Actively exploited CVEs | Free |

## Features

- **Multi-Source Ingestion** — Automated collectors with deduplication and scheduling
- **Automotive Enrichment** — CPE→asset mapping, attack vector classification, exploit maturity tracking
- **TARA Engine** — ISO 21434 compliant Impact × Feasibility scoring with graph-based attack path analysis
- **R155 Compliance** — Mapping to all 69 UNECE R155 Annex 5 threat vectors with gap tracking
- **Risk Scoring** — Composite scoring: CVSS × asset criticality × exploit maturity × attack path depth
- **Interactive Dashboard** — Threat feed, risk heatmap, attack path visualizer, TARA matrix, compliance tracker
- **Automation** — n8n workflows for alerting, digest reports, and health monitoring
- **PDF Reports** — TARA reports, compliance status, periodic summaries

## Project Structure

```
atira/
├── backend/           # Python FastAPI application
│   ├── app/
│   │   ├── api/       # Route handlers
│   │   ├── collectors/ # Data source collectors
│   │   ├── enrichment/ # Automotive enrichment engine
│   │   ├── tara/      # TARA engine (ISO 21434)
│   │   ├── compliance/ # R155 mapping
│   │   ├── scoring/   # Risk scoring engine
│   │   ├── models/    # SQLAlchemy models
│   │   ├── schemas/   # Pydantic schemas
│   │   ├── services/  # Business logic
│   │   ├── core/      # Config, auth, database
│   │   └── tasks/     # Celery tasks
│   └── alembic/       # DB migrations
├── frontend/          # React TypeScript dashboard
├── infra/             # Docker Compose, Nginx
├── n8n/               # Workflow exports
├── data/seed/         # Reference data (R155, assets, CPE taxonomy)
├── scripts/           # Setup & demo scripts
└── docs/              # Documentation
```

## Regulatory Context

Since **July 2024**, [UNECE R155](https://unece.org/transport/documents/2021/03/standards/un-regulation-no-155) is mandatory for all new vehicle type approvals across 54+ countries. OEMs and suppliers must maintain a **Cybersecurity Management System (CSMS)** that includes continuous threat monitoring and risk assessment per **[ISO/SAE 21434](https://www.iso.org/standard/70918.html)**.

ATIRA provides the tooling layer for this requirement.

## License

MIT

---

<p align="center">
  Built for the automotive cybersecurity community 🛡️🚗
</p>
