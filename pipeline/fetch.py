"""Download raw data from PlanetTerp into data/raw/."""
import json
import logging

from pipeline.config import RAW_DIR

log = logging.getLogger(__name__)

PAGE_SIZE = 100  # API maximum for /courses and /professors


def paginate(client, endpoint, **params):
    """Yield every item from a limit/offset endpoint until a short page comes back."""
    offset = 0
    while True:
        page = client.get(endpoint, limit=PAGE_SIZE, offset=offset, **params)
        yield from page
        if len(page) < PAGE_SIZE:
            return
        offset += PAGE_SIZE
        if offset % 1000 == 0:
            log.info("%s: fetched %d so far", endpoint, offset)


def save_json(data, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1))
    tmp.replace(path)  # atomic: never leaves a half-written file behind
    log.info("Wrote %s", path)


def fetch_courses(client, department=None, out_dir=RAW_DIR):
    """All courses (optionally one department) -> courses.json."""
    courses = list(paginate(client, "courses", department=department, reviews=False))
    log.info("Fetched %d courses", len(courses))
    save_json(courses, out_dir / "courses.json")
    return courses



def fetch_professors(client, department=None, out_dir=RAW_DIR):
    """All professors and TAs, with their reviews -> professors.json.

    The API can't filter professors by department, so when `department` is set
    we keep only people who have taught at least one course in it.
    """
    profs = list(paginate(client, "professors", reviews=True))
    if department:
        dept = department.upper()
        profs = [p for p in profs if any(c.startswith(dept) for c in p.get("courses", []))]
    n_reviews = sum(len(p.get("reviews") or []) for p in profs)
    log.info("Fetched %d professors with %d reviews", len(profs), n_reviews)
    save_json(profs, out_dir / "professors.json")
    return profs
