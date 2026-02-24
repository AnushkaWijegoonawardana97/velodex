# Skill: FastAPI Patterns for Velodex

Reusable patterns for building the Velodex FastAPI application.

---

## App Factory Pattern

```python
# velodex/web/app.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from velodex.config import settings
from velodex.web.routes import router
from velodex.scheduler import create_scheduler, start_scheduler, stop_scheduler

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown logic."""
    scheduler = create_scheduler(app)
    start_scheduler(scheduler)
    yield
    stop_scheduler(scheduler)

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )
    app.mount("/static", StaticFiles(directory="static"), name="static")
    app.include_router(router)
    app.state.runs = {}          # run_id → {status, message, digest}
    app.state.templates = Jinja2Templates(directory="templates")
    return app
```

---

## Route Patterns

### Page route (returns HTML)
```python
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse

router = APIRouter()

@router.get("/leaderboard", response_class=HTMLResponse)
async def leaderboard(request: Request):
    templates = request.app.state.templates
    stats = await asyncio.to_thread(load_season_stats)
    return templates.TemplateResponse(
        "leaderboard.html",
        {"request": request, "stats": list(stats.values())}
    )
```

### API route (returns JSON)
```python
from fastapi.responses import JSONResponse

@router.get("/api/search/riders")
async def search_riders_api(q: str = ""):
    if len(q) < 2:
        return JSONResponse({"results": []})
    results = await asyncio.to_thread(search_riders, q)
    return JSONResponse({"results": results})
```

### Background task with status polling
```python
import asyncio, uuid
from fastapi import BackgroundTasks

@router.post("/api/run")
async def trigger_run(request: Request):
    run_id = str(uuid.uuid4())
    request.app.state.runs[run_id] = {"status": "running", "message": "Starting..."}

    async def _run():
        try:
            digest = await asyncio.to_thread(run_weekly_digest_sync)
            request.app.state.runs[run_id] = {
                "status": "complete",
                "message": f"Digest complete — {len(digest.races)} races processed",
            }
        except Exception as e:
            request.app.state.runs[run_id] = {"status": "error", "message": str(e)}

    asyncio.create_task(_run())
    return JSONResponse({"run_id": run_id})

@router.get("/api/run/status/{run_id}")
async def run_status(run_id: str, request: Request):
    run = request.app.state.runs.get(run_id, {"status": "not_found", "message": ""})
    return JSONResponse(run)
```

### Redirect guard (setup wizard)
```python
from velodex.tracking import is_configured

@router.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    if not is_configured():
        return RedirectResponse(url="/setup", status_code=302)
    # ... render dashboard
```

---

## Jinja2 Template Context

Always include `request` in context:
```python
return templates.TemplateResponse(
    "page.html",
    {
        "request": request,        # required by Jinja2/FastAPI
        "page_title": "Dashboard", # used in base.html <title>
        "active_nav": "dashboard", # used by nav to highlight active link
        # ... page-specific data
    }
)
```

---

## Testing FastAPI Routes

```python
# tests/test_chunk6_webui.py
import pytest
from httpx import AsyncClient, ASGITransport
from velodex.web.app import create_app

@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("VELODEX_CACHE_TTL_DAYS", "30")
    # Point config to tmp dirs
    return create_app()

@pytest.mark.asyncio
async def test_dashboard_redirects_without_config(app):
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.get("/", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["location"] == "/setup"
```

---

## Error Responses

```python
from fastapi import HTTPException

# 404
raise HTTPException(status_code=404, detail="Week 2026-99 not found in cache")

# Custom error page (add exception handler in app factory)
@app.exception_handler(404)
async def not_found(request, exc):
    return templates.TemplateResponse(
        "404.html", {"request": request}, status_code=404
    )
```
