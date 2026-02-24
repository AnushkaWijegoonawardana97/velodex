# Skill: Web Scraping Patterns for FirstCycling

Patterns for scraping FirstCycling.com reliably, defensively, and politely.

---

## Core Principles
1. **Throttle every request** — minimum 1.5s between calls
2. **Retry on failure** — 3 attempts, exponential backoff via tenacity
3. **Cache everything** — never re-fetch what you already have
4. **Never crash the pipeline** — parse errors are warnings, not exceptions
5. **Use IDs, not names** — FirstCycling URLs use numeric IDs, always resolve names → IDs in setup

---

## Request Function (copy-paste ready)

```python
import time, requests
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

_last_request_time = 0.0
REQUEST_DELAY = 1.5

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; VelodexBot/1.0)",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml",
}

def _throttle():
    global _last_request_time
    elapsed = time.time() - _last_request_time
    if elapsed < REQUEST_DELAY:
        time.sleep(REQUEST_DELAY - elapsed)
    _last_request_time = time.time()

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type(requests.RequestException),
    reraise=True,
)
def _get(url: str, params: dict | None = None) -> requests.Response:
    _throttle()
    resp = requests.get(url, params=params, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    return resp
```

---

## Parsing a Results Table (defensive)

```python
from bs4 import BeautifulSoup
import re

def parse_results_table(soup: BeautifulSoup) -> list[dict]:
    results = []

    # Try multiple table selectors — FC page structure can vary
    table = (
        soup.find("table", class_=re.compile(r"result", re.I))
        or soup.find("table", id=re.compile(r"result", re.I))
        or _find_largest_table(soup)
    )
    if not table:
        logger.warning("No results table found on page")
        return results

    rows = table.find_all("tr")[1:]  # skip header row
    for row in rows:
        cols = row.find_all("td")
        if len(cols) < 2:
            continue
        try:
            result = _parse_result_row(cols)
            if result:
                results.append(result)
        except Exception as e:
            logger.debug(f"Row parse error (skipping): {e}")
            continue   # never let one bad row abort the whole parse

    return results

def _find_largest_table(soup: BeautifulSoup):
    """Fallback: find the table with the most rows."""
    tables = soup.find_all("table")
    if not tables:
        return None
    return max(tables, key=lambda t: len(t.find_all("tr")))
```

---

## Extracting Rider/Team IDs from Links

```python
def extract_rider_id(tag) -> int | None:
    """Extract numeric rider ID from <a href='rider.php?r=16973'>"""
    if not tag:
        return None
    href = tag.get("href", "")
    m = re.search(r"r=(\d+)", href)
    return int(m.group(1)) if m else None

def extract_team_id(tag) -> int | None:
    """Extract numeric team ID from <a href='team.php?l=21847'>"""
    if not tag:
        return None
    href = tag.get("href", "")
    m = re.search(r"l=(\d+)", href)
    return int(m.group(1)) if m else None
```

---

## Parsing Dates from FirstCycling Format

FC uses `DD.MM` format in calendar (e.g. `01.03` = March 1st):
```python
def parse_fc_date(date_str: str, year: int) -> date | None:
    """Parse '01.03' → date(year, 3, 1). Returns None on failure."""
    try:
        m = re.match(r"(\d{1,2})\.(\d{1,2})", date_str.strip())
        if m:
            return date(year, int(m.group(2)), int(m.group(1)))
    except Exception:
        pass
    return None

def parse_fc_date_range(text: str, year: int) -> tuple[date | None, date | None]:
    """Parse '01.03-07.03' → (date(year,3,1), date(year,3,7))."""
    parts = text.strip().split("-")
    start = parse_fc_date(parts[0], year)
    end = parse_fc_date(parts[-1], year) if len(parts) > 1 else start
    return start, end
```

---

## Handling Unicode Names

Rider names on FirstCycling include diacritics. Always normalise before comparison:
```python
import unicodedata

def normalise_name(name: str) -> str:
    """Strip diacritics and lowercase. 'Pogačar' → 'pogacar'"""
    nfkd = unicodedata.normalize("NFKD", name.lower())
    return "".join(c for c in nfkd if not unicodedata.combining(c))

def names_match(a: str, b: str) -> bool:
    na, nb = normalise_name(a), normalise_name(b)
    return na in nb or nb in na or na.split()[-1] in nb
```

---

## Mocking for Tests

Never make real HTTP calls in tests. Use `unittest.mock.patch`:
```python
from unittest.mock import patch, MagicMock

def mock_response(html_content: str) -> MagicMock:
    mock = MagicMock()
    mock.text = html_content
    mock.raise_for_status = lambda: None
    return mock

# In test:
with patch("velodex.fetcher._get", return_value=mock_response(SAMPLE_HTML)):
    results = fetch_race_results(race_dict, "2026-08")
```

Load fixture HTML from files:
```python
FIXTURES = Path(__file__).parent / "fixtures"

def load_fixture(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")
```
