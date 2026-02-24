# Velodex — Chunk 02: Data Fetcher
## FirstCycling Scraper · Cache Management · Rider/Team Search

> **Prerequisite:** Chunk 01 must be ✅ complete and tests passing.
> **Goal:** Fetch race calendars, race results, and rider/team search results from FirstCycling.com. Cache everything to JSON. Zero UI.

---

## What to Build

### Files to create / modify
```
velodex/fetcher.py
tests/test_chunk2_fetcher.py
```

---

## Architecture (locked)

### Rate Limiting
Every outgoing HTTP request **must** be throttled:
```python
REQUEST_DELAY = 1.5  # seconds minimum between any requests
```
Implement as a module-level `_throttle()` function called before every request.

### Retry Logic
Use **tenacity** on all HTTP calls:
```python
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type(requests.RequestException),
    reraise=True,
)
def _get(url, params=None) -> requests.Response:
    ...
```

### Cache Structure
```
cache/
  2026-08/
    calendar.json        ← list of race dicts for that week
    race_17.json         ← full RaceInfo dict for race ID 17
    race_9.json
  season.json            ← SeasonStats dict (managed by aggregator, not fetcher)
```

Cache functions:
- `_load_cache(week, filename) -> Any | None`
- `_save_cache(week, filename, data) -> None`
- `cleanup_old_cache() -> None` — delete folders older than `settings.cache_ttl_days`

---

### Public API (locked — these exact function signatures)

```python
def get_iso_week_range(week_str: str | None = None) -> tuple[date, date]:
    """Return (monday, sunday) for 'YYYY-WW' or previous week if None."""

def fetch_race_calendar(
    start: date, end: date, week: str, use_cache: bool = False
) -> list[dict]:
    """Scrape FirstCycling calendar for races in date range. Returns list of race dicts."""

def fetch_race_results(
    race: dict, week: str, use_cache: bool = False
) -> RaceInfo:
    """Fetch full results for a race. Returns populated RaceInfo model."""

def search_riders(query: str) -> list[dict]:
    """Search FirstCycling for riders. Returns [{'id', 'name', 'extra'}, ...]"""

def search_teams(query: str) -> list[dict]:
    """Search FirstCycling for teams. Returns [{'id', 'name', 'extra'}, ...]"""

def cleanup_old_cache() -> None:
    """Delete cache folders older than VELODEX_CACHE_TTL_DAYS."""
```

---

### FirstCycling URL Patterns
```
Calendar:       https://firstcycling.com/calendar.php?y={year}&m={month}&cat=1
Race results:   https://firstcycling.com/race.php?r={race_id}&y={year}
Stage results:  https://firstcycling.com/race.php?r={race_id}&y={year}&e={stage_id}
GC standings:   https://firstcycling.com/race.php?r={race_id}&y={year}&l=3
Rider search:   https://firstcycling.com/search.php?q={query}&cat=rider
Team search:    https://firstcycling.com/search.php?q={query}&cat=team
```

### Known Race IDs (hard-code as constants for reliability)
```python
MONUMENT_IDS = {1: "Milan–San Remo", 3: "Tour of Flanders",
                2: "Paris–Roubaix", 11: "Liège–Bastogne–Liège", 19: "Il Lombardia"}
GRAND_TOUR_IDS = {17: "Tour de France", 13: "Giro d'Italia", 23: "Vuelta a España"}
```

### Fallback Data
If FirstCycling search fails (network issue), fall back to a hard-coded list of the 10 most common tracked riders/teams. This ensures setup wizard works offline. Keep the fallback list in the fetcher module.

---

## Acceptance Criteria / Test Checkpoint

Tests in `tests/test_chunk2_fetcher.py` — use `unittest.mock.patch` to mock HTTP, **do not make real network calls in tests**.

```
✅ get_iso_week_range(None) returns previous Monday–Sunday
✅ get_iso_week_range("2026-08") returns correct Mon 16 Feb – Sun 22 Feb 2026
✅ fetch_race_calendar uses cache when use_cache=True and cache exists
✅ fetch_race_calendar saves to cache after fetch
✅ fetch_race_results returns valid RaceInfo with mocked HTML response
✅ fetch_race_results returns RaceInfo with empty results on parse failure (no raise)
✅ search_riders returns fallback list when network fails
✅ search_teams returns fallback list when network fails
✅ cleanup_old_cache removes folder older than TTL
✅ cleanup_old_cache does NOT remove folder within TTL
✅ _throttle() enforces minimum delay between calls
```

### Run tests
```bash
pytest tests/test_chunk2_fetcher.py -v
```

---

## Definition of Done
- [ ] All 11 tests pass
- [ ] No real HTTP calls in tests (all mocked)
- [ ] Rate limiting enforced on every request
- [ ] Cache hit/miss logged at INFO level
- [ ] `CLAUDE.md` chunk status updated: Chunk 2 → ✅
