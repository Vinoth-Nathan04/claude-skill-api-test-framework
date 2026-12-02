"""
Reusable assertions with HELPFUL failure messages.
Plain `assert r.status_code == 200` fails with "assert 500 == 200".
These show method, URL, status and body so you know exactly what broke.
"""
from typing import Iterable, Type

import requests
from jsonschema import ValidationError as JsonSchemaError, validate
from pydantic import BaseModel, ValidationError

from config import settings


def _ctx(r: requests.Response) -> str:
    return f"\n  {r.request.method} {r.url}\n  status={r.status_code}\n  body={r.text[:500]}"


def assert_status(r: requests.Response, expected):
    """expected: an int, or an iterable of acceptable ints (e.g. (200, 204))."""
    ok = r.status_code in expected if isinstance(expected, Iterable) else r.status_code == expected
    assert ok, f"Expected {expected}, got {r.status_code}{_ctx(r)}"


def assert_response_time(r: requests.Response, max_seconds: float = settings.MAX_RESPONSE_TIME):
    t = r.elapsed.total_seconds()
    assert t < max_seconds, f"Too slow: {t:.2f}s > {max_seconds}s{_ctx(r)}"


def assert_json_content_type(r: requests.Response):
    ct = r.headers.get("Content-Type", "")
    assert "json" in ct, f"Expected JSON, got Content-Type={ct!r}{_ctx(r)}"


def assert_header(r: requests.Response, name: str, expected: str = None):
    assert name in r.headers, f"Missing header {name!r}{_ctx(r)}"
    if expected is not None:
        assert r.headers[name] == expected, f"Header {name}={r.headers[name]!r}, expected {expected!r}"


def assert_keys(data: dict, *keys):
    missing = [k for k in keys if k not in data]
    assert not missing, f"Missing keys {missing} in {data}"


def assert_model(data, model: Type[BaseModel]):
    """Validate a dict (or list of dicts) against a pydantic model."""
    items = data if isinstance(data, list) else [data]
    for i, item in enumerate(items):
        try:
            model.model_validate(item)
        except ValidationError as e:
            raise AssertionError(f"Schema mismatch in item #{i} for {model.__name__}:\n{e}") from None


def assert_json_schema(data, schema: dict):
    try:
        validate(instance=data, schema=schema)
    except JsonSchemaError as e:
        raise AssertionError(f"JSON schema error at {list(e.absolute_path)}: {e.message}") from None


def assert_subset(expected: dict, actual: dict):
    """Every key/value in `expected` must appear in `actual` (actual may have more, e.g. 'id')."""
    diff = {k: (v, actual.get(k)) for k, v in expected.items() if actual.get(k) != v}
    assert not diff, f"Mismatched fields (expected, actual): {diff}"
