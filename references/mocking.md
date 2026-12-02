# Mocking HTTP with `responses`

`responses` intercepts `requests` calls, so the real `APIClient` and services run unchanged while no network is used. The template's `mock_api` fixture yields a `responses.RequestsMock`, and any request not registered on it raises `ConnectionError`.

Use mocks for:
- errors you can't trigger on demand (500, 503, 429, timeouts, malformed JSON)
- endpoints that don't exist yet, or are paid or rate limited
- checking what *your code sent* (headers, body, query)
- stateful flows when the real test API doesn't store data

Create the client for mock tests with `retries=0`. Otherwise urllib3 retries a mocked 503 and confuses call counts.

Mocks prove how the client and tests behave. They don't prove the real API behaves that way. In your final report, say which behaviours were only verified with mocks.

## Canned responses

```python
BASE = "https://shop.example.com/api"

@pytest.fixture
def shop():
    c = APIClient(base_url=BASE, token="test-token", retries=0)
    yield c
    c.close()

@pytest.mark.mock
def test_server_error_500(mock_api, shop):
    mock_api.get(f"{BASE}/products/1", json={"error": "db down"}, status=500)
    r = shop.get("/products/1")
    assert_status(r, 500)

@pytest.mark.mock
def test_timeout_is_raised(mock_api, shop):
    mock_api.get(f"{BASE}/slow", body=requests.exceptions.ReadTimeout("too slow"))
    with pytest.raises(requests.exceptions.ReadTimeout):
        shop.get("/slow")

@pytest.mark.mock
def test_rate_limited(mock_api, shop):
    mock_api.get(f"{BASE}/products", status=429, headers={"Retry-After": "30"})
    assert shop.get("/products").headers["Retry-After"] == "30"
```

## Checking the outgoing request

```python
@pytest.mark.mock
def test_sends_auth_and_body(mock_api, shop):
    mock_api.post(f"{BASE}/orders", status=201, json={"id": 1})
    shop.post("/orders", json={"sku": "SH-42", "qty": 2})
    sent = mock_api.calls[0].request
    assert sent.headers["Authorization"] == "Bearer test-token"
    assert json.loads(sent.body) == {"sku": "SH-42", "qty": 2}
```

Matchers restrict a mock to specific requests: `match=[responses.matchers.query_param_matcher({...}), responses.matchers.json_params_matcher({...}), responses.matchers.header_matcher({...})]`.

## Sequences

Registering the same URL several times returns the responses in order (useful for retry or polling logic):

```python
mock_api.get(f"{BASE}/status", status=503)
mock_api.get(f"{BASE}/status", status=200, json={"ok": True})
```

## Stateful fake backend

When you need create → read → delete to really persist, wire a small in-memory class in with `add_callback`. Each callback receives the request and returns `(status, headers, body_str)`.

```python
class FakeBackend:
    def __init__(self):
        self.items, self.next_id = {}, 1

    def register(self, mock):
        mock.add_callback(responses.POST, f"{BASE}/items", callback=self.create)
        mock.add_callback(responses.GET, re.compile(rf"{BASE}/items/\d+"), callback=self.get)
        mock.add_callback(responses.DELETE, re.compile(rf"{BASE}/items/\d+"), callback=self.delete)

    def create(self, req):
        data = json.loads(req.body)
        if not data.get("name"):
            return 422, {}, json.dumps({"error": "name required"})
        item = {"id": self.next_id, **data}
        self.items[self.next_id] = item
        self.next_id += 1
        return 201, {}, json.dumps(item)

    def get(self, req):
        item = self.items.get(int(req.url.rsplit("/", 1)[1]))
        return (200, {}, json.dumps(item)) if item else (404, {}, json.dumps({"error": "not found"}))

    def delete(self, req):
        return (204, {}, "") if self.items.pop(int(req.url.rsplit("/", 1)[1]), None) else (404, {}, "")

@pytest.fixture
def backend(mock_api):
    b = FakeBackend()
    b.register(mock_api)
    return b
```

Add auth (map tokens to users and return 401/403) to the fake when the flow needs ownership or permission checks.
