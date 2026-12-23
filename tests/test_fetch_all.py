import json

from pipeline import fetch_all
from pipeline.client import PlanetTerpClient
from tests.fakes import FakeResponse, FakeSession

COURSES = [{"department": "CMSC", "course_number": "131", "professors": ["Ada"]}]
PROFS = [{"name": "Ada", "courses": ["CMSC131"], "reviews": [{"rating": 5}, {"rating": 4}]}]


def handler(endpoint, params):
    if endpoint == "courses":
        return FakeResponse(200, COURSES if params["offset"] == 0 else [])
    if endpoint == "professors":
        return FakeResponse(200, PROFS if params["offset"] == 0 else [])
    if endpoint == "grades":
        return FakeResponse(200, [{"course": params["course"], "professor": "Ada", "A": 3}])
    return FakeResponse(404)


def test_end_to_end_writes_all_files(tmp_path):
    client = PlanetTerpClient(session=FakeSession(handler), sleep=lambda s: None)
    summary = fetch_all.main(["--dept", "cmsc", "--out", str(tmp_path)], client=client)

    assert (tmp_path / "courses.json").exists()
    assert (tmp_path / "professors.json").exists()
    assert (tmp_path / "grades" / "CMSC131.json").exists()
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["department"] == "CMSC"
    assert (summary["courses"], summary["professors"], summary["reviews"]) == (1, 1, 2)