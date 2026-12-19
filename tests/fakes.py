"""Fake HTTP session so tests never hit the real API."""


class FakeResponse:
    def __init__(self, status_code=200, payload=None):
        self.status_code = status_code
        self._payload = payload if payload is not None else []
        self.text = str(self._payload)

    def json(self):
        return self._payload


class FakeSession:
    """Routes requests to `handler(endpoint, params) -> FakeResponse`."""

    def __init__(self, handler):
        self.handler = handler
        self.headers = {}
        self.calls = []

    def get(self, url, params=None, timeout=None):
        endpoint = url.rsplit("/", 1)[-1]
        self.calls.append((endpoint, dict(params or {})))
        return self.handler(endpoint, dict(params or {}))