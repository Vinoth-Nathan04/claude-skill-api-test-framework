"""
SERVICES: the API version of the Page Object Model.
Each resource subclasses BaseService and sets ENDPOINT; resource-specific
endpoints become methods. Tests say  orders.get_by_id(1)  instead of building URLs.
Methods return the raw requests.Response so tests can check status, headers and timing.

Example:
    class OrdersAPI(BaseService):
        ENDPOINT = "/orders"

        def cancel(self, order_id):
            return self.client.post(f"{self.ENDPOINT}/{order_id}/cancel")

        def search(self, **filters):
            return self.client.get(self.ENDPOINT, params=filters)
"""
from core.api_client import APIClient


class BaseService:
    ENDPOINT = ""

    def __init__(self, client: APIClient):
        self.client = client

    def get_all(self, **params):
        return self.client.get(self.ENDPOINT, params=params or None)

    def get_by_id(self, item_id):
        return self.client.get(f"{self.ENDPOINT}/{item_id}")

    def create(self, payload: dict):
        return self.client.post(self.ENDPOINT, json=payload)

    def update(self, item_id, payload: dict):
        return self.client.put(f"{self.ENDPOINT}/{item_id}", json=payload)

    def partial_update(self, item_id, payload: dict):
        return self.client.patch(f"{self.ENDPOINT}/{item_id}", json=payload)

    def delete(self, item_id):
        return self.client.delete(f"{self.ENDPOINT}/{item_id}")
