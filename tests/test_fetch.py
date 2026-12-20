import json

from pipeline import fetch
from pipeline.client import PlanetTerpClient
from tests.fakes import FakeResponse, FakeSession


def make_client(handler):
    return PlanetTerpClient(session=FakeSession(handler), sleep=lambda s: None)


def paged(items):
    """Handler that serves `items` using the request's limit/offset."""
    def handler(endpoint, params):
        start, size = int(params["offset"]), int(params["limit"])
        return FakeResponse(200, items[start:start + size])
    return handler


def test_paginate_walks_all_pages():
    items = list(range(250))
    client = make_client(paged(items))
    assert list(fetch.paginate(client, "courses")) == items
    assert [p["offset"] for _, p in client.session.calls] == [0, 100, 200]


def test_paginate_exact_multiple_makes_one_extra_call():
    client = make_client(paged(list(range(200))))
    assert len(list(fetch.paginate(client, "courses"))) == 200
    assert len(client.session.calls) == 3  # last call returns []


def test_fetch_courses_writes_file(tmp_path):
    courses = [{"department": "CMSC", "course_number": "131", "professors": ["A"]}]
    client = make_client(paged(courses))
    fetch.fetch_courses(client, department="CMSC", out_dir=tmp_path)
    assert json.loads((tmp_path / "courses.json").read_text()) == courses
    assert client.session.calls[0][1]["department"] == "CMSC"



def test_fetch_professors_requests_reviews_and_filters_by_dept(tmp_path):
    profs = [
        {"name": "Ada", "courses": ["CMSC131", "MATH140"], "reviews": [{"rating": 5}]},
        {"name": "Bob", "courses": ["ENGL101"], "reviews": []},
    ]
    client = make_client(paged(profs))
    result = fetch.fetch_professors(client, department="cmsc", out_dir=tmp_path)
    assert [p["name"] for p in result] == ["Ada"]
    assert client.session.calls[0][1]["reviews"] == "true"
    assert json.loads((tmp_path / "professors.json").read_text()) == result