# Velodex 🚴

> Personal UCI road cycling race intelligence. Weekly digest of pro road races, tracked riders, and teams. Dark terminal aesthetic. Runs entirely on localhost.

**Author:** Anushka Wijegoonawardana

---

## What it does

Every week, Velodex automatically pulls results from UCI WorldTour and Pro Series races, filters for your tracked riders and teams, builds a season leaderboard, and delivers:

- 🌐 **Web UI** at `http://localhost:8080` — dark CLI-aesthetic dashboard
- 🖥️ **Terminal output** — Rich-formatted digest printed to stdout
- 📄 **PDF report** — saved to `reports/YYYY-WW.pdf`

---

## Quick Start

```bash
# 1. Clone and configure
git clone https://github.com/anushka/velodex
cd velodex
cp .env.example .env

# 2. Start the app
docker compose up

# 3. Open in browser
open http://localhost:8080
# Complete the setup wizard to add tracked riders and teams

# 4. Run your first digest
# Click "▶ RUN DIGEST" in the web UI
# — or —
docker compose run --rm velodex python main.py --run
```

---

## Requirements

- Docker Engine or Docker Desktop
- A modern browser (Chrome, Firefox, Safari, Edge)
- Internet access during digest runs

---

## Configuration

### Tracked riders and teams
Set up via the web UI wizard at `http://localhost:8080/setup`, or edit `config/tracking.yaml` directly:

```yaml
season: 2026
riders:
  - name: Tadej Pogacar
    fc_id: 16973
    nationality: SLO
    team: UAE Team Emirates
  - name: Remco Evenepoel
    fc_id: 67514
    nationality: BEL
    team: Soudal Quick-Step
teams:
  - name: UAE Team Emirates
    fc_id: 21847
```

### Environment variables
Copy `.env.example` to `.env` and edit:

```bash
VELODEX_PORT=8080
VELODEX_LOG_LEVEL=INFO
VELODEX_CACHE_TTL_DAYS=30
VELODEX_CRON_ENABLED=false          # set to true to enable Sunday auto-run
VELODEX_CRON_SCHEDULE=0 22 * * 0    # every Sunday at 22:00
OPENAI_API_KEY=                     # optional: enables AI narrative
```

---

## Usage

### Web UI (recommended)
| Page | URL | Description |
|---|---|---|
| Dashboard | `/` | Latest weekly digest |
| Leaderboard | `/leaderboard` | Season stats head-to-head |
| Entities | `/entities` | Tracked rider/team cards |
| Reports | `/reports` | Download past PDF reports |
| Setup | `/setup` | Add/remove tracked entities |
| Settings | `/settings` | Cron, cache, AI settings |

### CLI
```bash
# Run digest now (terminal output + PDF)
docker compose run --rm velodex python main.py --run

# Use cached data (no network)
docker compose run --rm velodex python main.py --use-cache

# Specific week
docker compose run --rm velodex python main.py --week 2026-08

# With AI commentary (requires OPENAI_API_KEY)
docker compose run --rm velodex python main.py --run --ai-summary

# Reset season stats
docker compose run --rm velodex python main.py --reset-season

# Re-open setup wizard
docker compose run --rm velodex python main.py --setup
```

---

## Automated Schedule (Cron)

To run automatically every Sunday at 22:00:

```bash
# In .env:
VELODEX_CRON_ENABLED=true
VELODEX_CRON_SCHEDULE=0 22 * * 0

# Restart the container
docker compose up -d
```

Or toggle via `http://localhost:8080/settings`.

---

## Development

### Project structure
See `CLAUDE.md` for full architecture documentation.

### Build chunks
The app is built in 8 sequential chunks — see `docs/agents/` for instructions per chunk.

### Running tests
```bash
# Unit tests
docker compose run --rm velodex pytest tests/ -v -m "not integration"

# Integration tests (container must be running)
docker compose up -d
RUN_INTEGRATION=true docker compose run --rm velodex pytest tests/ -v
```

### AI agent files
| File | Purpose |
|---|---|
| `CLAUDE.md` | Claude Code project context (auto-read) |
| `.cursor/rules/*.mdc` | Cursor AI rules per context |
| `docs/agents/chunk-0*.md` | Per-chunk build instructions |
| `docs/skills/*.md` | Reusable coding patterns |
| `docs/srs/Velodex_SRS_v3.1.md` | Full requirements |

---

## Data Sources

- **Primary:** [FirstCycling.com](https://firstcycling.com) via `FirstCyclingAPI` (MIT) + BeautifulSoup4
- **Supplementary:** [ProCyclingStats.com](https://www.procyclingstats.com) for jersey classifications

---

*Velodex v1.0 | Author: Anushka Wijegoonawardana | February 2026*
