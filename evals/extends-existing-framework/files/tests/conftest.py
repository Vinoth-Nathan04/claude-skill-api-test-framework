import pytest
from helpers.http import ApiHelper


@pytest.fixture(scope="session")
def api():
    return ApiHelper()
