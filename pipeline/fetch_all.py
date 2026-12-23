"""Download everything TerpMatch needs from PlanetTerp.

Examples:
    python -m pipeline.fetch_all --dept CMSC          # one department (fast, good for dev)
    python -m pipeline.fetch_all                      # all of UMD (~25k requests, a few hours)
    python -m pipeline.fetch_all --skip-grades        # courses + professors only
"""
import argparse
import json
import logging
import sys
import time
from pathlib import Path

from pipeline.client import PlanetTerpClient
from pipeline.config import RAW_DIR
from pipeline.fetch import fetch_courses, fetch_grades, fetch_professors, save_json


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dept", help="four-letter department code, e.g. CMSC")
    ap.add_argument("--out", type=Path, default=RAW_DIR, help="output folder (default: data/raw)")
    ap.add_argument("--interval", type=float, default=0.25, help="seconds between requests")
    ap.add_argument("--skip-grades", action="store_true", help="skip per-course grade downloads")
    ap.add_argument("--refresh", action="store_true", help="re-download grades already cached")
    ap.add_argument("-v", "--verbose", action="store_true")
    return ap.parse_args(argv)


def main(argv=None, client=None):
    args = parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format="%(asctime)s %(levelname)-7s %(message)s", datefmt="%H:%M:%S")
    dept = args.dept.upper() if args.dept else None
    if dept and len(dept) != 4:
        sys.exit("--dept must be a four-letter code like CMSC")

    client = client or PlanetTerpClient(min_interval=args.interval)
    start = time.time()

    courses = fetch_courses(client, department=dept, out_dir=args.out)
    profs = fetch_professors(client, department=dept, out_dir=args.out)
    failed = [] if args.skip_grades else fetch_grades(client, courses, out_dir=args.out,
                                                      refresh=args.refresh)

    summary = {
        "department": dept or "ALL",
        "courses": len(courses),
        "professors": len(profs),
        "reviews": sum(len(p.get("reviews") or []) for p in profs),
        "grade_files": len(list((args.out / "grades").glob("*.json"))) if not args.skip_grades else 0,
        "failed_grade_courses": failed,
        "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "seconds": round(time.time() - start, 1),
    }
    save_json(summary, args.out / "manifest.json")
    logging.info("Summary: %s", json.dumps({k: v for k, v in summary.items() if k != "failed_grade_courses"}))
    if failed:
        logging.warning("%d courses failed; re-run the same command to retry them", len(failed))
    return summary


if __name__ == "__main__":
    main()