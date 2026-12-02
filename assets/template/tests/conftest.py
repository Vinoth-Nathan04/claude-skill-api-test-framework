"""
SHARED FIXTURES - every test in tests/ can use these by argument name.
Scopes: function (default) | class | module | session (once per run).
Code before `yield` = setup, after = teardown (runs even if the test fails).

Add per resource:
    @pytest.fixture(scope="session")
    def orders_api(client):
        return OrdersAPI(client)

    @pytest.fixture
    def new_order(orders_api):
        r = orders_api.create(order_payload())
        assert r.status_code == 201, f"setup failed: {r.status_code} {r.text[:200]}"
        order = r.json()
        yield order
        orders_api.delete(order["id"])
"""
import pytest
import responses

from config import settings
from core.api_client import APIClient
from data.loader import load_json


def pytest_report_header(config):
    return f"ENV={settings.ENV} | BASE_URL={settings.BASE_URL} | AUTH={settings.AUTH_SCHEME}"


def pytest_collection_modifyitems(config, items):
    """Skip tests marked `destructive` unless ALLOW_DESTRUCTIVE=true (protects shared/prod envs)."""
    if settings.ALLOW_DESTRUCTIVE:
        return
    skip = pytest.mark.skip(reason="destructive test: set ALLOW_DESTRUCTIVE=true to run")
    for item in items:
        if "destructive" in item.keywords:
            item.add_marker(skip)


# ---------- clients ----------
@pytest.fixture(scope="session")
def client():
    c = APIClient()
    yield c
    c.close()


@pytest.fixture
def anonymous_client():
    """No credentials - for 401 tests. Function scope = fresh each time."""
    c = APIClient(token=None, auth_scheme="none")
    yield c
    c.close()


# ---------- data ----------
@pytest.fixture(scope="session")
def test_data():
    return load_json("test_data.json")


# ---------- mocking ----------
@pytest.fixture
def mock_api():
    """Fake server: any request NOT registered on it raises ConnectionError."""
    with responses.RequestsMock(assert_all_requests_are_fired=False) as rsps:
        yield rsps
