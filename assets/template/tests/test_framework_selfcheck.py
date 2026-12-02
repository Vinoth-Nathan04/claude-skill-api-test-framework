"""
Self-check of the framework plumbing using mocks only (no network).
Keep it: it proves client, auth header, logging and assertions work after any refactor.
"""
import json

import pytest

from core.api_client import APIClient
from utils.assertions import assert_status, assert_subset

BASE = "https://selfcheck.example.com/api"


@pytest.mark.mock
@pytest.mark.smoke
def test_client_sends_bearer_token_and_json(mock_api):
    mock_api.post(f"{BASE}/things", status=201, json={"id": 1, "name": "x"})
    with APIClient(base_url=BASE, token="t0k", auth_scheme="bearer", retries=0) as c:
        r = c.post("/things", json={"name": "x"})
    assert_status(r, 201)
    assert_subset({"name": "x"}, r.json())
    sent = mock_api.calls[0].request
    assert sent.headers["Authorization"] == "Bearer t0k"
    assert json.loads(sent.body) == {"name": "x"}


@pytest.mark.mock
def test_assert_status_message_is_helpful(mock_api):
    mock_api.get(f"{BASE}/boom", status=500, json={"error": "db down"})
    with APIClient(base_url=BASE, token=None, retries=0) as c:
        r = c.get("/boom")
    with pytest.raises(AssertionError, match="db down"):
        assert_status(r, 200)
