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
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```