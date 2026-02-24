# Velodex — Chunk 04: Aggregator
## Season Stats · Head-to-Head Comparison · Digest Builder

> **Prerequisite:** Chunks 01–03 must be ✅ complete.
> **Goal:** Accumulate season statistics from week performances, persist to `cache/season.json`, and assemble the final `WeeklyDigest` object.

---

## What to Build

### Files to create / modify
```
velodex/aggregator.py
tests/test_chunk4_aggregator.py
```

---

## Architecture (locked)

### `velodex/aggregator.py` — public API (signatures locked)

```python
def load_season_stats() -> dict[str, SeasonStats]:
    """Load from cache/season.json. Returns {key: SeasonStats}. Empty dict if missing."""

def save_season_stats(stats: dict[str, SeasonStats]) -> None:
    """Atomically write to cache/season.json."""

def reset_season_stats() -> None:
    """Delete cache/season.json."""

def extract_performances(races, cfg) -> list[EntityPerformance]:
    """Delegates to parser.extract_performances — re-exported here for clean imports."""

def update_season_stats(
    performances: list[EntityPerformance],
    cfg: TrackingConfig,
    iso_week: str,
) -> list[SeasonStats]:
    """Update and persist season stats. Returns full updated list."""

def build_digest(
    races: list[RaceInfo],
    cfg: TrackingConfig,
    iso_week: str,
    week_start: date,
    week_end: date,
    ai_narrative: str = "",
    upcoming: list[dict] | None = None,
) -> WeeklyDigest:
    """Orchestrate: extract_performances → update_season_stats → assemble WeeklyDigest."""
```

---

### Season Stats Key Format
Stats dict keys: `"rider_{fc_id}"` or `"team_{fc_id}"`
Example: `"rider_16973"` for Pogačar (FC ID 16973)

### Accumulation Logic (locked)

For each `EntityPerformance`:
```
pos_int = _pos_to_int(best_pos)

if pos_int < 9999:       # finished the race
    starts += 1
    if pos_int == 1:  wins += 1
    if pos_int <= 3:  podiums += 1
    if pos_int <= 10: top10 += 1

weekly_results[iso_week] = best_pos   # record this week's best result

if jersey_worn:
    jersey_days[jersey_worn] += 1
```

### Atomic Write
`save_season_stats` must write atomically — write to a temp file first, then rename. This prevents corruption if the process is killed mid-write:

```python
import tempfile, os
with tempfile.NamedTemporaryFile('w', dir=CACHE_DIR, delete=False, suffix='.tmp') as f:
    json.dump(data, f, default=str, indent=2)
    tmp_path = f.name
os.replace(tmp_path, SEASON_CACHE)  # atomic on POSIX
```

### Ensuring all tracked entities have stats entries
Before accumulating, ensure every rider and team from `cfg` has an entry in `stats_map`. Initialise missing entries with zeroes. This means a rider with no races this week still appears in the leaderboard with their existing cumulative stats.

---

## Acceptance Criteria / Test Checkpoint

Tests in `tests/test_chunk4_aggregator.py` — use in-memory temp dirs, no real file I/O to project dirs.

```
✅ load_season_stats returns empty dict when season.json missing
✅ save_season_stats writes valid JSON
✅ Round-trip: save then load returns identical SeasonStats
✅ save_season_stats is atomic (temp file + rename)
✅ reset_season_stats deletes season.json
✅ update_season_stats increments wins when pos=1
✅ update_season_stats increments podiums when pos<=3
✅ update_season_stats increments top10 when pos<=10
✅ update_season_stats does NOT increment starts for DNF
✅ update_season_stats records jersey_days correctly
✅ update_season_stats records weekly_results[iso_week]
✅ update_season_stats initialises missing entity with zero stats
✅ build_digest returns WeeklyDigest with correct iso_week
✅ build_digest includes all performances and season_stats
```

### Run tests
```bash
pytest tests/test_chunk4_aggregator.py -v
```

---

## Definition of Done
- [ ] All 14 tests pass
- [ ] Atomic write implemented correctly
- [ ] All tracked entities always appear in season_stats (even with no races)
- [ ] `CLAUDE.md` chunk status updated: Chunk 4 → ✅
