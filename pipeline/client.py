"""Thin, polite wrapper around the PlanetTerp REST API.

PlanetTerp needs no API key, but asks users not to hammer it, so every
request waits at least `min_interval` seconds after the previous one and
retries transient failures with exponential backoff.
"""
import logging
import time

import requests

from pipeline.config import BASE_URL

log = logging.getLogger(__name__)

RETRY_STATUSES = {429, 500, 502, 503, 504}


class PlanetTerpError(Exception):
    """Raised when a request fails after all retries."""


class PlanetTerpClient:
    def __init__(self, base_url=BASE_URL, min_interval=0.25, max_retries=4,
                 timeout=30, session=None, sleep=time.sleep):
        self.base_url = base_url.rstrip("/")
        self.min_interval = min_interval
        self.max_retries = max_retries
        self.timeout = timeout
        self.session = session or requests.Session()
        self.session.headers.setdefault("User-Agent", "TerpMatch/0.1 (student project)")
        self._sleep = sleep          # injectable so tests don't actually wait
        self._last_request = 0.0

    def _throttle(self):
        wait = self.min_interval - (time.monotonic() - self._last_request)
        if wait > 0:
            self._sleep(wait)
        self._last_request = time.monotonic()

    def get(self, endpoint, **params):
        """GET /<endpoint> and return parsed JSON. Booleans become 'true'/'false'."""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        params = {k: (str(v).lower() if isinstance(v, bool) else v)
                  for k, v in params.items() if v is not None}

        for attempt in range(self.max_retries + 1):
            self._throttle()
            try:
                resp = self.session.get(url, params=params, timeout=self.timeout)
            except requests.RequestException as exc:
                error = exc
            else:
                if resp.status_code == 200:
                    return resp.json()
                if resp.status_code not in RETRY_STATUSES:
                    raise PlanetTerpError(f"{resp.status_code} from {url} {params}: {resp.text[:200]}")
                error = PlanetTerpError(f"{resp.status_code} from {url}")

            backoff = 2 ** attempt
            log.warning("Request to %s failed (%s); retry %d/%d in %ds",
                        endpoint, error, attempt + 1, self.max_retries, backoff)
            if attempt < self.max_retries:
                self._sleep(backoff)

        raise PlanetTerpError(f"Giving up on {url} {params}") from error