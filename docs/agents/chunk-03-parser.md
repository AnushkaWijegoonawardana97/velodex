# Velodex — Chunk 03: Parser + Entity Filter
## HTML Result Parsing · Tracked Entity Cross-Reference

> **Prerequisite:** Chunks 01–02 must be ✅ complete.
> **Goal:** Parse raw HTML from FirstCycling into clean RaceResult/StageResult objects, then cross-reference against tracked riders and teams to produce EntityPerformance records.

---

## What to Build

### Files to create / modify
```
velodex/parser.py
tests/test_chunk3_parser.py
tests/fixtures/sample_oneday.html     ← saved HTML for testing
tests/fixtures/sample_stage.html      ← saved HTML for testing
```

---

## Architecture (locked)

### Module split
`parser.py` contains two logical sections — keep them in the same file but clearly separated with section comments:
1. **HTML Parsers** — convert raw HTML → pydantic models
2. **Entity Filter** — cross-reference results against `TrackingConfig`

---

### HTML Parsers (implementation flexible, output locked)

#### `parse_results_table(soup: BeautifulSoup) -> list[RaceResult]`
Parses a FirstCycling results table. Must handle:
- Standard finishers (position is a number)
- Special positions: DNF, DNS, OTL, DSQ — include these, do not skip
- Missing team links (some amateur riders have no team)
- Unicode rider names (Pogačar, Evenepoel, etc.)

#### `parse_oneday_race(soup: BeautifulSoup, race_info: RaceInfo) -> RaceInfo`
Populates `race_info.results` from the main results table.

#### `parse_stage_race(soup: BeautifulSoup, race_info: RaceInfo) -> RaceInfo`
Populates:
- `race_info.gc_top5` from GC standings page
- `race_info.jersey_gc` from GC leader name
- Triggers stage result fetches (calls `parse_results_table` per stage)

---

### Entity Filter (locked function signatures)

```python
def extract_performances(
    races: list[RaceInfo],
    cfg: TrackingConfig,
) -> list[EntityPerformance]:
    """Cross-reference race results with tracked entities.
    Returns one EntityPerformance per (entity, race) combination found."""
```

#### Name matching — `_name_match(tracked: str, found: str) -> bool`
Must handle these real-world cases:
- Diacritics: "Pogacar" matches "Pogačar"
- Name order: "van der Poel Mathieu" matches "Mathieu van der Poel"
- Partial last name: "Vingegaard" matches "Vingegaard Rasmussen Jonas"

Use `unicodedata.normalize("NFKD")` to strip diacritics before comparison.
Match if: normalized tracked ⊆ normalized found, OR normalized found ⊆ normalized tracked, OR last word of tracked ∈ normalized found.

#### Position ranking — `_pos_to_int(pos: str) -> int`
- Numbers → int (strip "st", "nd", "rd", "th" suffixes)
- DNF, DNS, OTL, DSQ → 9999
- Used to find best result across multiple stage appearances

#### Best result — `_best_result(results: list[RaceResult]) -> RaceResult | None`
Return the result with lowest `_pos_to_int(pos)`.

#### For tracked **riders**: produce one `EntityPerformance` per race containing:
- `best_pos` — best position across all stages/results in that race
- `jersey_worn` — if name matches any jersey holder field on RaceInfo
- `dnf` — True if best_pos is DNF/DNS/OTL/DSQ

#### For tracked **teams**: produce one `EntityPerformance` per race containing:
- `best_pos` — best individual rider position from that team
- `team_riders` — list of all team rider results (capped at 10)

---

## Acceptance Criteria / Test Checkpoint

Tests in `tests/test_chunk3_parser.py` — use saved HTML fixtures, **no network calls**.

```
✅ parse_results_table extracts correct pos, rider_name, team_name from fixture
✅ parse_results_table includes DNF/DNS rows with correct pos string
✅ parse_results_table handles missing team gracefully (empty string, no crash)
✅ _name_match("Pogacar", "Pogačar Tadej") returns True
✅ _name_match("van der Poel", "van der Poel Mathieu") returns True
✅ _name_match("Smith", "Jones Peter") returns False
✅ _pos_to_int("1st") returns 1
✅ _pos_to_int("DNF") returns 9999
✅ _pos_to_int("10") returns 10
✅ extract_performances returns EntityPerformance for tracked rider in race
✅ extract_performances returns empty list when no tracked entities in race
✅ extract_performances sets dnf=True when rider's best result is DNF
✅ extract_performances sets jersey_worn correctly when rider leads GC
✅ extract_performances returns team performance with team_riders populated
```

### Run tests
```bash
pytest tests/test_chunk3_parser.py -v
```

---

## Definition of Done
- [ ] All 14 tests pass
- [ ] HTML fixtures saved in `tests/fixtures/`
- [ ] `_name_match` handles diacritics correctly
- [ ] No crashes on malformed or incomplete HTML
- [ ] `CLAUDE.md` chunk status updated: Chunk 3 → ✅
