import requests

BASE = "https://jsonplaceholder.typicode.com"


class ApiHelper:
    """Our team's thin wrapper. All tests go through this."""

    def __init__(self, base=BASE):
        self.base = base
        self.s = requests.Session()
        self.s.headers["Accept"] = "application/json"

    def call(self, method, path, **kw):
        kw.setdefault("timeout", 10)
        return self.s.request(method, f"{self.base}{path}", **kw)


def expect_status(resp, code):
    assert resp.status_code == code, f"{resp.request.method} {resp.url} -> {resp.status_code}: {resp.text[:300]}"
