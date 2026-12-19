import pytest

from pipeline.client import PlanetTerpClient, PlanetTerpError
from tests.fakes import FakeResponse, FakeSession


def make_client(handler):
    return PlanetTerpClient(session=FakeSession(handler), sleep=lambda s: None)


def test_returns_json_and_lowercases_bools():
    client = make_client(lambda ep, p: FakeResponse(200, {"ok": True}))
    assert client.get("course", name="CMSC131", reviews=False) == {"ok": True}
    assert client.session.calls[0] == ("course", {"name": "CMSC131", "reviews": "false"})


def test_retries_on_server_error_then_succeeds():
    responses = iter([FakeResponse(503), FakeResponse(429), FakeResponse(200, [1])])
    client = make_client(lambda ep, p: next(responses))
    assert client.get("courses") == [1]
    assert len(client.session.calls) == 3


def test_client_error_is_not_retried():
    client = make_client(lambda ep, p: FakeResponse(400, {"error": "bad"}))
    with pytest.raises(PlanetTerpError):
        client.get("course", name="NOPE")
    assert len(client.session.calls) == 1


def test_gives_up_after_max_retries():
    client = make_client(lambda ep, p: FakeResponse(500))
    with pytest.raises(PlanetTerpError):
        client.get("courses")
    assert len(client.session.calls) == client.max_retries + 1