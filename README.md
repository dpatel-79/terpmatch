# TerpMatch

Find the best UMD professor for a course, ranked by the things *you* care about: grades, workload, and teaching clarity.

Data comes from the [PlanetTerp API](https://planetterp.com/api/) (course info, student reviews, and official grade distributions).

## Project layout

```
pipeline/     Python data pipeline (fetch -> clean -> score -> export)
data/raw/     Raw API responses (git-ignored)
tests/        Pytest suite
```

See [ROADMAP.md](ROADMAP.md) for progress.

## Setup

```bash
python -m venv .venv # Windows
python3 -m venv .venv # Mac
source .venv/bin/activate
pip install -r requirements.txt
```

## Fetching data

```bash
python -m pipeline.fetch_all --dept CMSC   # one department, a few minutes
python -m pipeline.fetch_all               # all of UMD, a few hours (resumable)
```

Writes to `data/raw/`:

| File | Contents |
|------|----------|
| `courses.json` | Every course: title, credits, professors, average GPA |
| `professors.json` | Every professor/TA with their student reviews |
| `grades/<COURSE>.json` | Section-level grade distributions (A+ through W) |
| `manifest.json` | Counts, timestamp, and any courses that failed |

Grade downloads are cached per course, so if a run is interrupted, re-running the same command picks up where it stopped.

## Tests

```bash
python -m pytest
```