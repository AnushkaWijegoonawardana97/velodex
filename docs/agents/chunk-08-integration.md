# Velodex — Chunk 08: Integration + Docker
## Dockerfile · docker-compose · E2E Tests · README

> **Prerequisite:** Chunks 01–07 must be ✅ complete and all tests passing.
> **Goal:** Package the application into a production-ready Docker image, write end-to-end integration tests against the full running stack, and finalise the README.

---

## What to Build

### Files to create / modify
```
Dockerfile
docker-compose.yml
.env.example
.dockerignore
.gitignore
README.md
tests/test_chunk8_integration.py
```

---

## Architecture (locked)

### Dockerfile — Multi-stage

```dockerfile
# Stage 1: Builder
FROM python:3.11-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Stage 2: Runtime
FROM python:3.11-slim AS runtime
# WeasyPrint system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz0b libffi-dev \
    fonts-liberation && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY . .
# Non-root user
RUN useradd -m velodex && chown -R velodex:velodex /app
USER velodex
EXPOSE 8080
CMD ["python", "main.py"]
```

### docker-compose.yml
```yaml
services:
  velodex:
    build: .
    image: velodex:latest
    ports:
      - "8080:8080"
    volumes:
      - ./config:/app/config
      - ./cache:/app/cache
      - ./reports:/app/reports
    env_file:
      - .env
    restart: unless-stopped
```

### `.env.example`
```
VELODEX_PORT=8080
VELODEX_LOG_LEVEL=INFO
VELODEX_CACHE_TTL_DAYS=30
VELODEX_CRON_ENABLED=false
VELODEX_CRON_SCHEDULE=0 22 * * 0
OPENAI_API_KEY=
```

### `.dockerignore`
```
__pycache__/
*.pyc
.env
cache/
reports/
config/tracking.yaml
.git/
tests/
docs/
*.md
```

### `.gitignore`
```
__pycache__/
*.pyc
.env
cache/
reports/
config/tracking.yaml
.pytest_cache/
dist/
*.egg-info/
```

---

### E2E Test Strategy

Tests in `tests/test_chunk8_integration.py` test the **full running Docker container** using `httpx`.

Set a `TEST_BASE_URL` env var (default `http://localhost:8080`). These tests require the container to be running — they are marked `@pytest.mark.integration` and skipped by default in CI unless `RUN_INTEGRATION=true`.

```
✅ GET http://localhost:8080/ returns 200
✅ GET /setup returns 200
✅ POST /setup with sample tracking data → 302 redirect → / returns 200
✅ GET /leaderboard returns 200 with HTML
✅ GET /api/search/riders?q=pogacar returns JSON list with at least 1 result
✅ POST /api/run returns JSON with run_id key
✅ GET /api/run/status/{run_id} returns status in (running, complete, error)
✅ After run completes: GET /reports returns HTML listing a .pdf file
✅ PDF file exists at reports/ volume mount on host
✅ Terminal output produced (check container logs contain "VELODEX")
```

Run integration tests:
```bash
# Start container first
docker compose up -d

# Run integration tests
RUN_INTEGRATION=true pytest tests/test_chunk8_integration.py -v -m integration
```

---

### README.md Structure
```markdown
# Velodex 🚴

> Personal UCI road cycling race intelligence. Weekly digest of pro road races,
> tracked riders, and teams. Dark terminal aesthetic. Runs on localhost.

## Quick Start
## Requirements
## Setup
## Usage (Web UI)
## Usage (CLI)
## Configuration (tracking.yaml)
## Environment Variables
## Scheduler (Cron)
## Development
## Project Structure
## Author
```

---

## Acceptance Criteria / Test Checkpoint

```
✅ docker compose build completes without errors
✅ docker compose up starts and /health returns 200
✅ Image size under 600 MB (docker image ls)
✅ Container runs as non-root user
✅ All integration E2E tests pass against running container
✅ Volumes persist data between container restarts
✅ PDF saved to reports/ on host after run
✅ README has Quick Start section with working commands
```

### Run all tests (full suite)
```bash
# Unit tests (no container needed)
pytest tests/ -v -m "not integration"

# Integration tests (container required)
docker compose up -d
RUN_INTEGRATION=true pytest tests/ -v
```

---

## Definition of Done
- [ ] All 8 E2E integration tests pass against running container
- [ ] Full test suite (`pytest tests/ -m "not integration"`) — 100% passing
- [ ] `docker image ls velodex` shows image under 600 MB
- [ ] README complete with working Quick Start instructions
- [ ] `CLAUDE.md` chunk status — ALL chunks → ✅
- [ ] Tag release: `git tag v1.0.0`
