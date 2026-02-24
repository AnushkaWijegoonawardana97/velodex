# Skill: Testing Patterns for Velodex

Pytest patterns used across all 8 build chunks.

---

## Setup

```bash
pip install pytest pytest-asyncio httpx
```

`tests/conftest.py`:
```python
import pytest
from pathlib import Path

# Mark all async tests without needing per-test decorator
pytest_plugins = ['pytest_asyncio']

@pytest.fixture(autouse=True)
def tmp_config(tmp_path, monkeypatch):
    """Redirect all config/cache/reports paths to tmp_path for every test."""
    monkeypatch.setenv("VELODEX_LOG_LEVEL", "WARNING")
    # Override path constants
    import velodex.config as cfg
    cfg.CONFIG_DIR = tmp_path / "config"
    cfg.CACHE_DIR = tmp_path / "cache"
    cfg.REPORTS_DIR = tmp_path / "reports"
    cfg.TRACKING_FILE = cfg.CONFIG_DIR / "tracking.yaml"
    cfg.SEASON_CACHE = cfg.CACHE_DIR / "season.json"
    for d in (cfg.CONFIG_DIR, cfg.CACHE_DIR, cfg.REPORTS_DIR):
        d.mkdir(parents=True, exist_ok=True)
    return tmp_path

@pytest.fixture
def sample_tracking_config():
    from velodex.models import TrackingConfig, TrackedRider, TrackedTeam
    return TrackingConfig(
        season=2026,
        riders=[
            TrackedRider(name="Tadej Pogacar", fc_id=16973, nationality="SLO", team="UAE Team Emirates"),
            TrackedRider(name="Remco Evenepoel", fc_id=67514, nationality="BEL", team="Soudal Quick-Step"),
        ],
        teams=[
            TrackedTeam(name="UAE Team Emirates", fc_id=21847),
        ]
    )

@pytest.fixture
def sample_race_info():
    from velodex.models import RaceInfo, RaceResult
    from datetime import date
    return RaceInfo(
        race_id=1, name="Milan-San Remo", year=2026,
        category="Monument", country="ITA",
        start_date=date(2026, 3, 22), end_date=date(2026, 3, 22),
        results=[
            RaceResult(pos="1", rider_name="Tadej Pogacar", rider_id=16973,
                      team_name="UAE Team Emirates", team_id=21847, gap="0:00"),
            RaceResult(pos="2", rider_name="Remco Evenepoel", rider_id=67514,
                      team_name="Soudal Quick-Step", gap="+0:05"),
            RaceResult(pos="DNF", rider_name="Wout van Aert", rider_id=26359,
                      team_name="Visma-Lease a Bike", gap=""),
        ]
    )
```

---

## Mocking HTTP (Chunk 2 pattern)

```python
from unittest.mock import patch, MagicMock

def make_mock_response(html: str) -> MagicMock:
    mock = MagicMock()
    mock.text = html
    mock.raise_for_status.return_value = None
    mock.status_code = 200
    return mock

# Usage:
def test_fetch_race_results(tmp_config):
    from velodex.fetcher import fetch_race_results
    sample_html = (Path(__file__).parent / "fixtures" / "sample_oneday.html").read_text()

    with patch("velodex.fetcher._get", return_value=make_mock_response(sample_html)):
        result = fetch_race_results(
            {"race_id": 1, "name": "Test Race", "year": 2026, "is_stage_race": False},
            "2026-08"
        )
    assert result.race_id == 1
    assert len(result.results) > 0
```

---

## Testing FastAPI Routes (Chunk 6 pattern)

```python
import pytest
from httpx import AsyncClient, ASGITransport
from velodex.web.app import create_app

@pytest.fixture
def app(sample_tracking_config, tmp_config):
    from velodex.tracking import save_tracking
    save_tracking(sample_tracking_config)  # pre-configure so wizard doesn't redirect
    return create_app()

@pytest.mark.asyncio
async def test_dashboard_returns_200(app):
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        response = await client.get("/")
    assert response.status_code == 200
    assert "VELODEX" in response.text

@pytest.mark.asyncio
async def test_search_riders_returns_json(app):
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        response = await client.get("/api/search/riders?q=pogacar")
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
```

---

## Testing File I/O (Chunk 1, 4 pattern)

```python
def test_save_and_load_tracking(tmp_config, sample_tracking_config):
    from velodex.tracking import save_tracking, load_tracking
    save_tracking(sample_tracking_config)
    loaded = load_tracking()
    assert loaded is not None
    assert loaded.season == 2026
    assert len(loaded.riders) == 2
    assert loaded.riders[0].name == "Tadej Pogacar"

def test_load_tracking_returns_none_when_missing(tmp_config):
    from velodex.tracking import load_tracking
    # tmp_config ensures no tracking.yaml exists
    assert load_tracking() is None
```

---

## Running Tests

```bash
# Run a single chunk
pytest tests/test_chunk1_foundation.py -v

# Run all unit tests (no integration)
pytest tests/ -v -m "not integration"

# Run with coverage
pytest tests/ --cov=velodex --cov-report=term-missing -m "not integration"

# Run integration tests (requires running Docker container)
RUN_INTEGRATION=true pytest tests/test_chunk8_integration.py -v -m integration

# Run in watch mode (install pytest-watch)
ptw tests/ -- -m "not integration"
```

---

## Integration Test Skip Pattern

```python
import os, pytest

integration = pytest.mark.skipif(
    not os.getenv("RUN_INTEGRATION"),
    reason="Set RUN_INTEGRATION=true to run integration tests"
)

@integration
def test_app_is_running():
    import httpx
    base = os.getenv("TEST_BASE_URL", "http://localhost:8080")
    resp = httpx.get(f"{base}/")
    assert resp.status_code == 200
```
