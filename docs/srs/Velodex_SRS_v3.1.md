# Velodex — Software Requirements Specification v3.1

**Author:** Anushka Wijegoonawardana
**Version:** 3.1 | February 2026
**Status:** Approved

---

## Revision History

| Ver | Date | Author | Summary |
|---|---|---|---|
| 1.0 | Feb 2026 | Anushka Wijegoonawardana | Initial SRS |
| 2.0 | Feb 2026 | Anushka Wijegoonawardana | Added FirstCycling as primary source; FR-00 Setup Wizard |
| 3.0 | Feb 2026 | Anushka Wijegoonawardana | Web UI (FastAPI dark CLI aesthetic); cron scheduling; terminal + PDF always-on |
| 3.1 | Feb 2026 | Anushka Wijegoonawardana | Project renamed to **Velodex**; all UCWD references updated; env prefix → `VELODEX_` |

---

## 1. Introduction

### 1.1 Purpose
This SRS defines the complete functional and non-functional requirements for **Velodex** — a personal UCI road cycling race intelligence application that automatically compiles and delivers a structured weekly digest of professional road cycling events. The system runs entirely on the user's local machine via Docker and is accessible at `http://localhost:8080`.

### 1.2 Scope
Velodex shall:
- Collect race results for all UCI WorldTour and major ProSeries road cycling events from the preceding ISO week (Monday–Sunday)
- Serve a local web UI with a dark terminal aesthetic at `http://localhost:8080` with pages for weekly digest, season leaderboard, tracked entities, and historical reports
- Track cumulative season statistics (starts, wins, podiums, top-10) per tracked entity
- Support manual triggering (web UI button or CLI) and optional automated cron scheduling (default: Sunday 22:00)
- Always output a Rich terminal digest to stdout on every run
- Always save a PDF report to `reports/YYYY-WW.pdf` on every run
- Run entirely on localhost via Docker — no cloud services required except the optional AI narrative

### 1.3 Definitions

| Term | Definition |
|---|---|
| Velodex | This application — personal UCI cycling weekly digest tool |
| ISO week | Mon–Sun week identified as YYYY-WW per ISO 8601 |
| Tracked entity | A rider or team the user has chosen to follow |
| fc_id | Numeric FirstCycling database ID for a rider or team |
| Grand Tour | Tour de France, Giro d'Italia, or Vuelta a España |
| Monument | One of the five Classic one-day races |
| GC | General Classification — cumulative time standings in stage races |
| WorldTour | UCI's highest professional road cycling tier |

---

## 2. Product Overview

### 2.1 Product Perspective
Velodex is a standalone personal-use application. It exposes a dark-themed terminal-aesthetic web UI at `http://localhost:8080`. There is no external server, no cloud dependency, and no database beyond a lightweight local JSON cache.

The app can be triggered two ways:
- **Manual** — user clicks "Run Digest Now" in the web UI, or runs a Docker CLI command
- **Automatic** — optional APScheduler cron inside the container (default: every Sunday at 22:00, disabled by default)

On every run: a Rich terminal digest is printed to stdout AND a PDF report is saved to `reports/`.

On first run: browser redirects to a setup wizard to configure tracked riders and teams.

### 2.2 User Characteristics
A single cycling enthusiast with basic Docker familiarity. All interaction through the browser. No programming required. May occasionally edit `config/tracking.yaml` directly.

### 2.3 Product Functions Summary

| ID | Function | Description |
|---|---|---|
| FR-00 | First-Run Setup Wizard | Web UI wizard to capture tracked riders/teams before first use |
| FR-01 | Weekly Race Fetcher | Retrieve all UCI WorldTour/ProSeries races from the previous ISO week |
| FR-02 | Race Result Parser | Extract stage winners, GC standings, jersey holders, top-10 finishers |
| FR-03 | Tracked Entity Filter | Cross-reference results against user-configured riders and teams |
| FR-04 | Season Stats Aggregator | Cumulative wins, podiums, top-10, starts per tracked entity |
| FR-05 | Head-to-Head Comparison | Side-by-side season stats for all tracked entities |
| FR-06 | Web UI — Dashboard | Dark CLI-aesthetic web app at localhost:8080 |
| FR-07 | Terminal Output (Rich) | Always-on Rich terminal digest printed to stdout on every run |
| FR-08 | PDF Report Generator | Always-on WeasyPrint PDF saved to `reports/YYYY-WW.pdf` every run |
| FR-09 | Scheduler (Cron) | Optional automated weekly run via APScheduler cron |
| FR-10 | AI Narrative (Optional) | ChatGPT commentary paragraph, flag/settings gated |
| FR-11 | Local Data Cache | JSON cache for offline re-runs and season stat persistence |

---

## 3. Functional Requirements

### FR-00: First-Run Setup Wizard (Web UI)
On first execution (no `config/tracking.yaml`), redirect browser to `/setup`. Steps:
1. Confirm season year
2. Search and select tracked riders (live search → FirstCycling → up to 5 matches per query)
3. Search and select tracked teams (same pattern)
4. Review and save → writes `config/tracking.yaml` → redirect to dashboard

Re-accessible anytime via Settings page. Accepts 1–20 riders, 1–20 teams.

### FR-01: Weekly Race Fetcher
- Fetch UCI WorldTour and HC-level races for the ISO week range (Monday–Sunday)
- Source: FirstCycling calendar (`firstcycling.com/calendar.php`)
- Default: previous week. Override with `--week YYYY-WW`
- Cache all fetched data in `cache/YYYY-WW/`

### FR-02: Race Result Parser
For each race fetched:
- **One-day races:** top-10 finishers, winner
- **Stage races:** per-stage winners, final GC top-5, jersey holders (GC, points, mountains, youth)
- Handle DNF, DNS, OTL, DSQ
- Handle Unicode names (diacritics)

### FR-03: Tracked Entity Filter
Cross-reference all results against `config/tracking.yaml`. Match by `fc_id` (primary) or normalised name (fallback). Produce one `EntityPerformance` record per (entity × race).

### FR-04: Season Stats Aggregator
Accumulate per tracked entity across all weeks of the season:
- `starts`, `wins`, `podiums` (≤3), `top10` (≤10)
- DNF does not count as a start
- Persist to `cache/season.json` (atomic write)

### FR-05: Head-to-Head Comparison
Season leaderboard page (`/leaderboard`) shows all tracked entities sorted by wins DESC, podiums DESC, top10 DESC.

### FR-06: Web UI — Dark CLI Aesthetic
FastAPI + Jinja2 at `http://localhost:8080`.

| Route | Page |
|---|---|
| `/` | Dashboard — latest digest overview |
| `/digest/{week}` | Full weekly digest |
| `/leaderboard` | Season leaderboard |
| `/entities` | Tracked entity cards |
| `/reports` | PDF archive with download links |
| `/setup` | Setup wizard |
| `/settings` | Cron, cache, API key settings |
| `POST /api/run` | Trigger digest run |
| `GET /api/run/status/{id}` | Poll run status |

**Design:** `#0d0d0d` background, `#00ff41` green accent, `#00bcd4` cyan, JetBrains Mono font, sharp-bordered tables, no external CSS frameworks.

### FR-07: Terminal Output — Always On
Rich-formatted digest printed to stdout on every single run. Cannot be disabled. Sections A–E matching web UI structure. Positions colour-coded: green (1st), yellow (2nd–3rd), red (DNF).

### FR-08: PDF Report — Always On
WeasyPrint PDF saved to `reports/YYYY-WW.pdf` on every run. Cannot be disabled. PDF failure is non-fatal — logs warning, does not abort run.

### FR-09: Scheduler
- **Manual:** "Run Digest Now" button in web UI, or `python main.py --run`
- **Cron:** APScheduler inside Docker, default `0 22 * * 0`, **disabled by default**
- Enable via `VELODEX_CRON_ENABLED=true` or Settings page
- If run already in progress when cron fires: skip and log warning

### FR-10: AI Narrative (Optional)
If `OPENAI_API_KEY` set and enabled: call GPT-4o-mini to generate 150–250 word commentary. Silently skipped otherwise.

### FR-11: Local Cache
- Raw data: `cache/YYYY-WW/*.json` (TTL: `VELODEX_CACHE_TTL_DAYS`, default 30)
- Season stats: `cache/season.json` (atomic write)
- `--use-cache` flag: skip fetch, use cached data

---

## 4. Non-Functional Requirements

### 4.1 Performance
- Full weekly run (3–5 races): complete within 3 minutes on 10 Mbps connection
- Web UI dashboard: load in under 2 seconds when data is cached
- PDF generation: under 30 seconds

### 4.2 Reliability
- Single race fetch failure must not abort the full pipeline
- PDF failure must not prevent terminal output or web UI update
- Retry all HTTP requests 3× with exponential backoff

### 4.3 Usability
- `docker compose up` → open browser → app ready
- Setup wizard completable in under 5 minutes
- "Run Digest Now" button triggers pipeline with live progress indicator

### 4.4 Maintainability
- Each data source isolated in its own adapter
- Files under 300 lines
- Type hints on all functions
- pytest coverage on all chunks

### 4.5 Security
- No credentials in code — env vars only
- Web UI served on localhost only (not internet-facing)
- No auth required (personal use, local only)

---

## 5. Data Sources

### 5.1 Primary — FirstCycling.com
Accessed via `FirstCyclingAPI` (PyPI, MIT) and direct scraping with BeautifulSoup4.

| Endpoint | Data |
|---|---|
| `calendar.php?y=&m=&cat=1` | Race calendar |
| `race.php?r=&y=` | Race/stage results |
| `race.php?r=&y=&l=3` | GC standings |
| `search.php?q=&cat=rider` | Rider search |
| `search.php?q=&cat=team` | Team search |

Rate limit: 1.5s between requests. Headers: descriptive User-Agent.

### 5.2 Supplementary — ProCyclingStats
Used for jersey classification data not available in FirstCycling. Same scraping approach.

---

## 6. Architecture

### 6.1 Pipeline
```
docker compose up
       │
       ▼
FastAPI Web Server (localhost:8080)
       │  POST /api/run  (or APScheduler cron)
       ▼
[FR-01] Fetcher ──── cache/YYYY-WW/
       │
       ▼
[FR-02/03] Parser + Entity Filter
       │
       ▼
[FR-04/05] Aggregator ──── cache/season.json
       │
       ├──▶ [FR-07] Rich Terminal Output (stdout) — always
       ├──▶ [FR-08] WeasyPrint PDF (reports/) — always
       └──▶ [FR-10] ChatGPT Narrative — optional
```

### 6.2 Technology Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11 |
| Web Framework | FastAPI + Uvicorn |
| Templates | Jinja2 |
| Primary Data | FirstCyclingAPI + BeautifulSoup4 |
| Supplementary | procyclingstats |
| HTTP | requests + tenacity |
| Validation | pydantic v2 |
| Tabular | pandas |
| Terminal | rich |
| PDF | WeasyPrint |
| Scheduler | APScheduler |
| Config | PyYAML + pydantic-settings |
| Container | Docker + Compose |
| Testing | pytest + pytest-asyncio + httpx |

### 6.3 Directory Structure
```
velodex/
├── CLAUDE.md
├── .cursor/rules/
├── docs/srs/          ← this file
├── docs/agents/       ← chunk-01 through chunk-08
├── docs/skills/       ← reusable skill guides
├── velodex/           ← Python package
│   ├── config.py
│   ├── models.py
│   ├── tracking.py
│   ├── fetcher.py
│   ├── parser.py
│   ├── aggregator.py
│   ├── reporter.py
│   ├── scheduler.py
│   ├── ai_summary.py
│   └── web/
│       ├── app.py
│       └── routes.py
├── templates/
├── static/
├── config/
├── cache/
├── reports/
├── tests/
├── main.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

---

## 7. Deployment

### 7.1 Quick Start
```bash
git clone https://github.com/anushka/velodex
cd velodex
cp .env.example .env
docker compose up
# Open http://localhost:8080
```

### 7.2 Docker
- Multi-stage build (builder + runtime)
- Non-root user inside container
- Port: `8080:8080`
- Volumes: `./config`, `./cache`, `./reports`

### 7.3 Environment Variables

| Variable | Default | Description |
|---|---|---|
| `VELODEX_PORT` | `8080` | Web UI port |
| `VELODEX_LOG_LEVEL` | `INFO` | Logging verbosity |
| `VELODEX_CACHE_TTL_DAYS` | `30` | Cache expiry in days |
| `VELODEX_CRON_ENABLED` | `false` | Enable automatic scheduling |
| `VELODEX_CRON_SCHEDULE` | `0 22 * * 0` | Cron expression |
| `OPENAI_API_KEY` | _(empty)_ | Enables AI narrative |

### 7.4 CLI Commands
```bash
docker compose up                                        # start web app
docker compose run --rm velodex python main.py --run     # manual digest run
docker compose run --rm velodex python main.py --use-cache
docker compose run --rm velodex python main.py --week 2026-08
docker compose run --rm velodex python main.py --reset-season
docker compose run --rm velodex pytest tests/ -v
```

---

## 8. Constraints & Assumptions
- FirstCycling and ProCyclingStats are scraped sources — site changes may break parsing
- Race results published 1–2 hours after race finish; Sunday night cron captures complete data
- WeasyPrint system libraries are mandatory (included in Docker image, adds ~200 MB)
- Web UI served on localhost only — not intended for internet exposure
- Cron is disabled by default — user must explicitly enable
- User can identify correct rider/team from a short disambiguating list during setup

---

*Velodex SRS v3.1 | Author: Anushka Wijegoonawardana | February 2026*
