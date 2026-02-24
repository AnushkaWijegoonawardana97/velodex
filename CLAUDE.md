# Velodex — Claude Code Project Context

> **Read this file first on every session.** It is the single source of truth for project
> context, architecture decisions, conventions, and current build status.

---

## 1. What is Velodex?

Velodex is a personal UCI road cycling race intelligence application built by
**Anushka Wijegoonawardana**. It runs entirely on localhost via Docker and delivers
a structured weekly digest of professional road cycling results with a focus on
tracked riders and teams.

- **Web UI:** Dark CLI-aesthetic interface at `http://localhost:8080` (FastAPI + Jinja2)
- **Terminal:** Rich-formatted digest printed to stdout on every run
- **PDF:** WeasyPrint report saved to `reports/YYYY-WW.pdf` on every run
- **Data sources:** FirstCycling.com (primary) + ProCyclingStats (supplementary)
- **Scheduling:** Manual (web UI button) + optional cron (APScheduler, default Sunday 22:00)

Full requirements: `docs/srs/Velodex_SRS_v3.1.md`

---

## 2. Technology Stack (locked — do not change without updating SRS)

| Layer | Technology |
|---|---|
| Language | Python 3.11 |
| Web framework | FastAPI + Uvicorn |
| Templates | Jinja2 |
| Primary data | FirstCyclingAPI (PyPI) + requests/BeautifulSoup4 scraping |
| Supplementary data | procyclingstats (PyPI) |
| Data validation | pydantic v2 |
| Tabular processing | pandas |
| Terminal output | rich |
| PDF generation | WeasyPrint |
| Scheduler | APScheduler |
| Config | PyYAML |
| Container | Docker + Docker Compose |
| Testing | pytest + pytest-asyncio + httpx |

---

## 3. Project Structure

```
velodex/
├── CLAUDE.md                        ← you are here
├── .cursor/rules/                   ← Cursor AI rules
├── docs/
│   ├── srs/Velodex_SRS_v3.1.md     ← full requirements
│   ├── agents/                      ← per-chunk agent instructions
│   └── skills/                      ← reusable coding skill guides
├── velodex/                         ← Python package
│   ├── __init__.py
│   ├── config.py                    ← settings (pydantic-settings)
│   ├── models.py                    ← pydantic data models
│   ├── tracking.py                  ← tracking.yaml read/write
│   ├── fetcher.py                   ← data fetching + caching
│   ├── parser.py                    ← result parsing + entity filter
│   ├── aggregator.py                ← season stats + head-to-head
│   ├── reporter.py                  ← terminal (Rich) + PDF (WeasyPrint)
│   ├── scheduler.py                 ← APScheduler cron jobs
│   ├── ai_summary.py                ← optional ChatGPT narrative
│   └── web/
│       ├── __init__.py
│       ├── app.py                   ← FastAPI app factory
│       └── routes.py                ← all page + API routes
├── templates/                       ← Jinja2 HTML templates
│   ├── base.html
│   ├── dashboard.html
│   ├── digest.html
│   ├── leaderboard.html
│   ├── entities.html
│   ├── reports.html
│   ├── setup.html
│   └── settings.html
├── static/
│   ├── css/main.css                 ← dark CLI aesthetic stylesheet
│   └── js/app.js                    ← minimal JS (run-now polling, typeahead)
├── config/
│   └── tracking.yaml                ← user tracking config (git-ignored)
├── cache/                           ← auto-managed JSON cache (git-ignored)
├── reports/                         ← generated PDFs (git-ignored)
├── tests/
│   ├── conftest.py
│   ├── test_chunk1_foundation.py
│   ├── test_chunk2_fetcher.py
│   ├── test_chunk3_parser.py
│   ├── test_chunk4_aggregator.py
│   ├── test_chunk5_reporter.py
│   ├── test_chunk6_webui.py
│   ├── test_chunk7_scheduler.py
│   └── test_chunk8_integration.py
├── main.py                          ← entry point
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 4. Build Chunks (current status)

| Chunk | Feature | Status |
|---|---|---|
| 1 | Foundation — models, config, tracking | ⬜ not started |
| 2 | Data Fetcher — FirstCycling + cache | ⬜ not started |
| 3 | Parser + Entity Filter | ⬜ not started |
| 4 | Aggregator — season stats | ⬜ not started |
| 5 | Reporter — terminal + PDF | ⬜ not started |
| 6 | Web UI — FastAPI + all pages | ⬜ not started |
| 7 | Scheduler — cron + manual trigger | ⬜ not started |
| 8 | Integration — Docker + E2E tests | ⬜ not started |

**Update this table as chunks are completed.** Change ⬜ → 🔄 (in progress) → ✅ (done + tests passing).

---

## 5. Architecture Decisions (locked)

- **No database.** All persistence is JSON files in `cache/` and `config/`.
- **PDF always on.** WeasyPrint runs on every digest — not a flag.
- **Terminal always on.** Rich output on every run — not a flag.
- **Cron off by default.** User must explicitly enable in Settings.
- **Pydantic v2 only.** Use `model_dump()` not `.dict()`, `model_validate()` not `.parse_obj()`.
- **FastAPI async routes** for all web endpoints. Blocking I/O (scraping) runs in `asyncio.to_thread()`.
- **Jinja2 server-side rendering** — no React, no Vue, no heavy JS frameworks.
- **Minimal JS** — only what is needed for: run-now polling, search typeahead in setup wizard, progress indicator.
- **Env vars prefixed `VELODEX_`** — loaded via pydantic-settings from `.env` file.
- **Retry logic via tenacity** — 3 attempts, exponential backoff, on all HTTP requests.
- **Rate limiting** — minimum 1.5s between requests to any external host.

---

## 6. Coding Conventions

- **Python style:** Black formatting, isort imports, type hints on all functions.
- **File length:** Keep files under 300 lines. Split into sub-modules if exceeded.
- **Error handling:** Never let a single race failure abort the full pipeline. Log warnings, continue.
- **Logging:** Use Python `logging` module, not `print()`. Logger name = module name.
- **Tests:** Every chunk must have passing pytest tests before moving to the next chunk.
- **No secrets in code:** API keys via env vars only. Never log them.
- **Comments:** Docstring on every module and every public function.

---

## 7. Key File Locations

| What | Where |
|---|---|
| SRS (full requirements) | `docs/srs/Velodex_SRS_v3.1.md` |
| Agent instructions | `docs/agents/chunk-XX-*.md` |
| Skill guides | `docs/skills/*.md` |
| Tracking config | `config/tracking.yaml` |
| Season stats cache | `cache/season.json` |
| Weekly cache | `cache/YYYY-WW/` |
| PDF reports | `reports/YYYY-WW.pdf` |

---

## 8. Running the Project

```bash
# Start the web app
docker compose up

# Access web UI
open http://localhost:8080

# Manual CLI run (terminal output + PDF)
docker compose run --rm velodex python main.py --run

# Run tests
docker compose run --rm velodex pytest tests/ -v

# Re-generate from cache (no network)
docker compose run --rm velodex python main.py --use-cache
```

---

## 9. Environment Variables

```bash
VELODEX_PORT=8080
VELODEX_LOG_LEVEL=INFO
VELODEX_CACHE_TTL_DAYS=30
VELODEX_CRON_ENABLED=false
VELODEX_CRON_SCHEDULE="0 22 * * 0"
OPENAI_API_KEY=            # optional — enables AI narrative
```

---

*Last updated: February 2026 | Author: Anushka Wijegoonawardana*
