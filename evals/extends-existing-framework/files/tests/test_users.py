import pytest
from helpers.http import expect_status


class TestUsers:
    @pytest.mark.smoke
    def test_list_users(self, api):
        r = api.call("GET", "/users")
        expect_status(r, 200)
        assert len(r.json()) == 10

    def test_user_not_found(self, api):
        expect_status(api.call("GET", "/users/0"), 404)
