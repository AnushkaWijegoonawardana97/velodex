# Velodex — Chunk 07: Scheduler
## APScheduler Cron · Manual Trigger · CLI Entry Point · main.py

> **Prerequisite:** Chunks 01–06 must be ✅ complete.
> **Goal:** Wire together the full pipeline into a single `main.py` entry point, add APScheduler for automated runs, and ensure both manual CLI and cron-triggered runs produce identical output.

---

## What to Build

### Files to create / modify
```
velodex/scheduler.py
main.py
tests/test_chunk7_scheduler.py
```

---

## Architecture (locked)

### `velodex/scheduler.py`

```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

def create_scheduler(app) -> AsyncIOScheduler:
    """Create and return configured scheduler. Does NOT start it."""

def start_scheduler(scheduler: AsyncIOScheduler) -> None:
    """Start scheduler if VELODEX_CRON_ENABLED=true."""

def stop_scheduler(scheduler: AsyncIOScheduler) -> None:
    """Graceful shutdown."""

async def run_weekly_digest(
    week_str: str | None = None,
    use_cache: bool = False,
    ai_summary: bool = False,
) -> WeeklyDigest:
    """
    Full pipeline run. Called by both cron and manual trigger.
    Steps:
      1. Load tracking config (raise if not configured)
      2. Get week range
      3. Fetch calendar (or load from cache)
      4. Fetch race results for each race
      5. Parse + filter entities
      6. Aggregate season stats
      7. Generate AI narrative (if enabled + key present)
      8. print_digest() — always
      9. generate_pdf() — always
      10. Return WeeklyDigest
    """
```

**Cron integration with FastAPI lifecycle:**
```python
# In velodex/web/app.py — add lifespan
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler = create_scheduler(app)
    start_scheduler(scheduler)
    yield
    stop_scheduler(scheduler)

app = FastAPI(lifespan=lifespan, ...)
```

---

### `main.py` — CLI Entry Point

```bash
python main.py                    # start web server (default)
python main.py --run              # run digest now (terminal + PDF), no web server
python main.py --use-cache        # run digest using cached data
python main.py --week 2026-08     # run for specific week
python main.py --ai-summary       # include ChatGPT narrative
python main.py --reset-season     # clear season stats (prompts confirmation)
python main.py --setup            # open browser to setup wizard
```

Use `argparse`. When `--run` (or any run flag) is passed, run the pipeline and exit — do not start the web server. When no flags (or `--web`), start FastAPI with `uvicorn`.

**`--reset-season` must prompt:**
```
Are you sure you want to reset all season stats? This cannot be undone. [y/N]:
```
Only proceed if user types `y` or `yes`.

---

### Cron Schedule Configuration

Default: `"0 22 * * 0"` (every Sunday 22:00 local time)

The schedule must be configurable:
1. Via `VELODEX_CRON_SCHEDULE` env var
2. Via Settings page in the web UI (writes to `.env` or app state)

When cron fires:
- Log `INFO: Cron triggered — running weekly digest for week YYYY-WW`
- Run `run_weekly_digest()` exactly as manual trigger would
- Log `INFO: Cron run complete — PDF saved to reports/YYYY-WW.pdf`
- If a run is already in progress: log `WARNING: Cron skipped — run already in progress`

---

## Acceptance Criteria / Test Checkpoint

Tests in `tests/test_chunk7_scheduler.py` — mock the pipeline, do not make real calls.

```
✅ run_weekly_digest calls fetch, parse, aggregate, print_digest, generate_pdf in order
✅ run_weekly_digest raises RuntimeError when tracking.yaml not configured
✅ run_weekly_digest uses cache when use_cache=True
✅ Cron job is NOT started when VELODEX_CRON_ENABLED=false
✅ Cron job IS started when VELODEX_CRON_ENABLED=true
✅ Cron trigger uses correct schedule from VELODEX_CRON_SCHEDULE
✅ Second cron trigger skipped when run already in progress
✅ main.py --run runs pipeline and exits (does not start uvicorn)
✅ main.py --reset-season deletes season.json after 'y' confirmation
✅ main.py --reset-season does nothing after 'n' answer
```

### Run tests
```bash
pytest tests/test_chunk7_scheduler.py -v
```

---

## Definition of Done
- [ ] All 10 tests pass
- [ ] `python main.py --run` produces terminal output and saves PDF
- [ ] `docker compose up` starts server and cron respects `VELODEX_CRON_ENABLED`
- [ ] `CLAUDE.md` chunk status updated: Chunk 7 → ✅
