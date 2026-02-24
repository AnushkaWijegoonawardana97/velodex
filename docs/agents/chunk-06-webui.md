# Velodex — Chunk 06: Web UI
## FastAPI App · All Pages · Dark CLI Aesthetic · Setup Wizard

> **Prerequisite:** Chunks 01–05 must be ✅ complete.
> **Goal:** Build the full web application — FastAPI backend, all Jinja2 pages, dark CLI-aesthetic CSS, setup wizard with live search, and run-now trigger with progress polling.

---

## What to Build

### Files to create / modify
```
velodex/web/__init__.py
velodex/web/app.py
velodex/web/routes.py
templates/base.html
templates/dashboard.html
templates/digest.html
templates/leaderboard.html
templates/entities.html
templates/reports.html
templates/setup.html
templates/settings.html
templates/404.html
static/css/main.css
static/js/app.js
tests/test_chunk6_webui.py
```

---

## Architecture (locked)

### `velodex/web/app.py` — App Factory
```python
def create_app() -> FastAPI:
    app = FastAPI(title="Velodex", version=settings.app_version)
    app.mount("/static", StaticFiles(directory="static"), name="static")
    templates = Jinja2Templates(directory="templates")
    app.include_router(router)
    # Startup: check if configured, set app state
    return app
```

### `velodex/web/routes.py` — All Routes

| Method | Route | Handler | Template |
|---|---|---|---|
| GET | `/` | `dashboard` | `dashboard.html` |
| GET | `/digest/{week}` | `digest_page` | `digest.html` |
| GET | `/leaderboard` | `leaderboard` | `leaderboard.html` |
| GET | `/entities` | `entities` | `entities.html` |
| GET | `/reports` | `reports_archive` | `reports.html` |
| GET | `/setup` | `setup_wizard` | `setup.html` |
| POST | `/setup` | `save_setup` | redirect → `/` |
| GET | `/settings` | `settings_page` | `settings.html` |
| POST | `/settings` | `save_settings` | redirect → `/settings` |
| GET | `/api/search/riders` | `search_riders_api` | JSON |
| GET | `/api/search/teams` | `search_teams_api` | JSON |
| POST | `/api/run` | `trigger_run` | JSON `{run_id}` |
| GET | `/api/run/status/{run_id}` | `run_status` | JSON `{status, message}` |

**Redirect rule:** If `tracking.yaml` missing, ALL GET routes except `/setup` and `/static` redirect to `/setup`.

### Async Pattern
All routes must be `async def`. Blocking calls (fetcher, reporter) wrapped in `asyncio.to_thread()`.

### Run-Now Flow
1. `POST /api/run` → generates a `run_id` (UUID), starts background task via `asyncio.create_task()`, returns `{"run_id": "..."}` immediately
2. Background task runs full pipeline: fetch → parse → aggregate → print_digest → generate_pdf
3. `GET /api/run/status/{run_id}` → returns `{"status": "running"|"complete"|"error", "message": "..."}`
4. Store run state in app state dict: `app.state.runs = {run_id: {...}}`

---

### CSS Design System (from `.cursor/rules/frontend.mdc`)
Implement in `static/css/main.css`:
- CSS custom properties for the full colour palette
- `.velo-table` — sharp-bordered data table, alternating row shading `#141414` / `#1a1a1a`
- `.velo-card` — dark card with subtle green glow box-shadow
- `.velo-badge` variants: `--win` (green), `--podium` (yellow), `--dnf` (red), `--dns` (dim)
- `.velo-section-header` — cyan underline, monospace
- `.velo-nav` — fixed top navbar with green accent border-bottom
- `.velo-progress` — animated progress bar for run-now status

### Setup Wizard (multi-step, single page)
Three steps controlled by JS show/hide (no page reloads between steps):
1. **Season** — year input
2. **Riders** — search input with live typeahead hitting `/api/search/riders`, shows cards with confirm button
3. **Teams** — same pattern for `/api/search/teams`
4. **Confirm** — review list, submit `POST /setup`

Typeahead: debounce 400ms, minimum 2 characters, show max 5 results as selectable cards.

---

## Acceptance Criteria / Test Checkpoint

Tests in `tests/test_chunk6_webui.py` using `httpx.AsyncClient`.

```
✅ GET / returns 200 when tracking.yaml configured
✅ GET / redirects to /setup when tracking.yaml missing
✅ GET /setup returns 200 always (no redirect loop)
✅ GET /leaderboard returns 200 with season stats data
✅ GET /reports returns 200 with list of PDF files
✅ GET /api/search/riders?q=pogacar returns JSON list
✅ GET /api/search/teams?q=uae returns JSON list
✅ POST /api/run returns JSON with run_id
✅ GET /api/run/status/{run_id} returns status dict
✅ POST /setup with valid data saves tracking.yaml and redirects
✅ All pages render without template errors (check for no "UndefinedError")
✅ Static files served at /static/css/main.css
```

### Run tests
```bash
pytest tests/test_chunk6_webui.py -v
```

---

## Definition of Done
- [ ] All 12 tests pass
- [ ] Run `docker compose up` and visit `http://localhost:8080` — pages load
- [ ] Setup wizard completes in browser with live search working
- [ ] "Run Digest Now" button triggers run and shows progress indicator
- [ ] All 8 pages visually match dark CLI aesthetic
- [ ] `CLAUDE.md` chunk status updated: Chunk 6 → ✅
