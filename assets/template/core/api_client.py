"""
CORE CLIENT: everything HTTP-related lives here once.
  - one requests.Session (connection reuse, shared headers, cookies)
  - base URL joining, default timeout, SSL verification
  - auth (bearer / api key / basic) - change auth here, not in 300 tests
  - automatic retries for transient 502/503/504 (never for POST)
  - request/response logging with secrets masked
"""
import json
from typing import Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config import settings
from core.logger import get_logger

log = get_logger("api")

SENSITIVE_HEADERS = {"authorization", "cookie", "set-cookie", settings.API_KEY_HEADER.lower()}


class APIClient:
    def __init__(self, base_url: str = settings.BASE_URL,
                 token: Optional[str] = settings.API_TOKEN,
                 auth_scheme: str = settings.AUTH_SCHEME,
                 timeout: float = settings.TIMEOUT,
                 retries: int = settings.RETRIES,
                 verify: bool = settings.VERIFY_SSL):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.auth_scheme = auth_scheme
        self.session = requests.Session()
        self.session.verify = verify
        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "api-test-framework/1.0",
        })

        if auth_scheme == "basic" and settings.BASIC_USER:
            self.session.auth = (settings.BASIC_USER, settings.BASIC_PASSWORD)
        elif token:
            self.set_token(token)

        retry = Retry(total=retries, backoff_factor=0.5,
                      status_forcelist=[502, 503, 504],
                      allowed_methods=["GET", "HEAD", "PUT", "DELETE", "PATCH", "OPTIONS"],
                      raise_on_status=False)
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    # ---------- auth ----------
    def set_token(self, token: str):
        if self.auth_scheme == "api_key":
            self.session.headers[settings.API_KEY_HEADER] = token
        else:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def clear_token(self):
        self.session.headers.pop("Authorization", None)
        self.session.headers.pop(settings.API_KEY_HEADER, None)
        self.session.auth = None

    # ---------- core ----------
    def url(self, endpoint: str) -> str:
        if endpoint.startswith(("http://", "https://")):
            return endpoint
        return f"{self.base_url}/{endpoint.lstrip('/')}"

    def request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        url = self.url(endpoint)
        kwargs.setdefault("timeout", self.timeout)

        body = kwargs.get("json", kwargs.get("data"))
        log.info(f"--> {method} {url}"
                 + (f" params={kwargs['params']}" if kwargs.get("params") else "")
                 + (f" body={json.dumps(body)[:300]}" if isinstance(body, (dict, list)) else ""))

        response = self.session.request(method, url, **kwargs)

        log.info(f"<-- {response.status_code} {response.reason} "
                 f"({response.elapsed.total_seconds():.2f}s) {response.text[:200]!r}")
        log.debug(f"    request headers: {self._masked(response.request.headers)}")
        return response

    @staticmethod
    def _masked(headers) -> dict:
        return {k: ("***" if k.lower() in SENSITIVE_HEADERS else v) for k, v in headers.items()}

    def get(self, endpoint, **kw):     return self.request("GET", endpoint, **kw)
    def post(self, endpoint, **kw):    return self.request("POST", endpoint, **kw)
    def put(self, endpoint, **kw):     return self.request("PUT", endpoint, **kw)
    def patch(self, endpoint, **kw):   return self.request("PATCH", endpoint, **kw)
    def delete(self, endpoint, **kw):  return self.request("DELETE", endpoint, **kw)
    def head(self, endpoint, **kw):    return self.request("HEAD", endpoint, **kw)
    def options(self, endpoint, **kw): return self.request("OPTIONS", endpoint, **kw)

    # ---------- lifecycle ----------
    def close(self):
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
