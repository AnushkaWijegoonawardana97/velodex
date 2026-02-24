# Velodex — Chunk 01: Foundation
## Models · Config · Tracking Config I/O

> **Prerequisite:** Read `CLAUDE.md` before starting.
> **Goal:** Build the data foundation — all pydantic models, app settings, and tracking config read/write. No network calls. No UI. Pure data layer.

---

## What to Build

### Files to create
```
velodex/config.py
velodex/models.py
velodex/tracking.py
config/tracking.yaml          ← example only, git-ignored
.env.example
tests/test_chunk1_foundation.py
```

---

## Architecture (locked)

### `velodex/config.py`
Use **pydantic-settings** `BaseSettings`. All env vars prefixed `VELODEX_`.

```python
class Settings(BaseSettings):
    app_name: str = "Velodex"
    app_version: str = "1.0.0"
    host: str = "0.0.0.0"
    port: int = 8080
    debug: bool = False
    openai_api_key: str = ""
    cache_ttl_days: int = 30
    log_level: str = "INFO"
    cron_enabled: bool = False
    cron_schedule: str = "0 22 * * 0"

    model_config = SettingsConfigDict(
        env_prefix="VELODEX_",
        env_file=".env",
        extra="ignore"
    )

settings = Settings()
```

Path constants (all derived from `BASE_DIR = Path(__file__).parent.parent`):
- `CONFIG_DIR`, `CACHE_DIR`, `REPORTS_DIR`, `TRACKING_FILE`, `SEASON_CACHE`
- Each directory must be auto-created on import.

---

### `velodex/models.py`
All models use **pydantic v2**. These are the exact models required — implementation is flexible but field names and types are locked:

```
TrackedRider     name, fc_id, nationality, team
TrackedTeam      name, fc_id
TrackingConfig   season, riders: list[TrackedRider], teams: list[TrackedTeam]

RaceResult       pos, rider_name, rider_id?, team_name, team_id?, time, gap,
                 uci_points?, nationality
StageResult      stage_num, stage_date?, stage_name, winner, winner_team,
                 gc_leader, gc_leader_team, results: list[RaceResult]
RaceInfo         race_id, name, year, category, country, start_date?, end_date?,
                 is_stage_race, results, stages, gc_top5, jersey_gc,
                 jersey_points, jersey_mountains, jersey_youth
EntityPerformance entity_name, entity_type (rider|team), race_name, race_id,
                  best_pos, best_stage, gap, jersey_worn, dnf, team_riders
SeasonStats      name, entity_type, fc_id, season, starts, wins, podiums,
                 top10, grand_tour_gc, jersey_days, weekly_results
WeeklyDigest     iso_week, week_start, week_end, generated_at, races,
                 performances, season_stats, ai_narrative, upcoming_races
```

---

### `velodex/tracking.py`
Four public functions — implementation flexible:
- `load_tracking() -> TrackingConfig | None`
- `save_tracking(cfg: TrackingConfig) -> None`
- `is_configured() -> bool`
- `default_config() -> TrackingConfig`

---

## Acceptance Criteria / Test Checkpoint

All tests in `tests/test_chunk1_foundation.py` must pass green.

```
✅ Settings load from env vars with VELODEX_ prefix
✅ All path constants exist and directories are created on import
✅ All pydantic models instantiate correctly with valid data
✅ All pydantic models raise ValidationError on invalid data
✅ save_tracking() writes valid YAML to tracking.yaml
✅ load_tracking() returns None when file does not exist
✅ load_tracking() returns TrackingConfig when file exists
✅ is_configured() returns False when no riders or teams
✅ is_configured() returns True when at least one entity exists
✅ Round-trip: save then load returns identical TrackingConfig
```

### Run tests
```bash
pytest tests/test_chunk1_foundation.py -v
```

---

## Definition of Done
- [ ] All files created with correct structure
- [ ] All 10 test cases pass
- [ ] No pydantic v1 syntax anywhere (no `.dict()`, no `.parse_obj()`)
- [ ] `CLAUDE.md` chunk status updated: Chunk 1 → ✅
