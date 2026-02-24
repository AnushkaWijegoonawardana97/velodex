# Skill: Pydantic v2 Patterns for Velodex

Quick reference for pydantic v2 as used in Velodex. Do NOT use v1 syntax.

---

## v1 vs v2 — Quick Reference

| Task | ❌ v1 (forbidden) | ✅ v2 (required) |
|---|---|---|
| Serialise to dict | `model.dict()` | `model.model_dump()` |
| Serialise to JSON | `model.json()` | `model.model_dump_json()` |
| Deserialise from dict | `Model.parse_obj(d)` | `Model.model_validate(d)` |
| Deserialise from JSON | `Model.parse_raw(s)` | `Model.model_validate_json(s)` |
| Copy with changes | `model.copy(update={})` | `model.model_copy(update={})` |
| Settings class | `class Config:` | `model_config = SettingsConfigDict(...)` |
| Validators | `@validator` | `@field_validator` |

---

## Defining Models

```python
from pydantic import BaseModel, Field
from typing import Optional

class RaceResult(BaseModel):
    pos: str
    rider_name: str
    rider_id: Optional[int] = None
    team_name: str = ""
    gap: str = ""
    uci_points: Optional[float] = None

class RaceInfo(BaseModel):
    race_id: int
    name: str
    results: list[RaceResult] = Field(default_factory=list)
    is_stage_race: bool = False
```

---

## Field Validators (v2)

```python
from pydantic import field_validator

class TrackedRider(BaseModel):
    name: str
    fc_id: int

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Rider name cannot be empty")
        return v.strip()

    @field_validator("fc_id")
    @classmethod
    def valid_id(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("fc_id must be positive")
        return v
```

---

## Settings with pydantic-settings

```python
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    port: int = 8080
    cron_enabled: bool = False
    openai_api_key: str = ""

    model_config = SettingsConfigDict(
        env_prefix="VELODEX_",    # reads VELODEX_PORT, VELODEX_CRON_ENABLED etc.
        env_file=".env",
        extra="ignore",           # ignore unknown env vars
    )

settings = Settings()
```

---

## Serialising for JSON Cache

```python
# Save to JSON (handles date, datetime automatically)
data = digest.model_dump(mode="json")  # mode="json" converts dates to strings
with open(cache_file, "w") as f:
    json.dump(data, f, indent=2)

# Or use model's own JSON serialiser
json_str = digest.model_dump_json(indent=2)

# Load from JSON cache
with open(cache_file) as f:
    data = json.load(f)
digest = WeeklyDigest.model_validate(data)
```

---

## Nested Model Updates

```python
# Create updated copy without mutating original
updated = stats.model_copy(update={"wins": stats.wins + 1, "podiums": stats.podiums + 1})
```

---

## Common Gotchas

```python
# ❌ This fails in pydantic v2 — list[str] not list[str] | None
optional_list: list[str] | None = None  # OK in v2

# ✅ Default empty list — use Field(default_factory=list)
results: list[RaceResult] = Field(default_factory=list)  # correct
results: list[RaceResult] = []  # also works in v2 (mutable default is safe)

# ❌ Arbitrary types need explicit config in v2
from pydantic import ConfigDict
class MyModel(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    path: Path  # needs arbitrary_types_allowed
```
