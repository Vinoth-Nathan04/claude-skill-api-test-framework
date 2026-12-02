# Test design checklist for an API

Use this to decide *what* to test. Not every endpoint needs every row. Pick what is meaningful for the endpoint's risk, and tell the user what you deliberately left out.

## Contents
1. Markers
2. Per-endpoint checklist
3. Negative-input matrix
4. Auth and permissions matrix
5. Data-driven tests
6. End-to-end flows
7. Performance checks
8. Avoiding flaky tests
9. File layout and naming

---

## 1. Markers

Register these in `pytest.ini` (the template already does). `--strict-markers` turns a typo into an error instead of a silently unselected test.

| Marker | Meaning | Typical CI use |
|---|---|---|
| `smoke` | a few fast, critical, read-only checks | every commit, first stage |
| `regression` | full functional coverage | every PR / nightly |
| `contract` | response shape matches schema | every PR |
| `negative` | invalid input, error handling | every PR |
| `auth` | authentication, authorization, headers | every PR |
| `mock` | uses a fake server, no network | always (fast) |
| `e2e` | multi-step business flow | nightly |
| `perf` | response-time budgets | nightly, not blocking |

A test can carry several markers (`@pytest.mark.auth` + `@pytest.mark.negative`).

## 2. Per-endpoint checklist

**GET collection** (`GET /orders`)
- 200, JSON content type, returns a list
- every item matches the model (`assert_model(list, Model)`)
- filters/query params actually filter (`all(o["status"] == "PAID" for o in items)`)
- pagination: page size respected, next page differs, out-of-range page is empty or 404 as documented
- sorting, if supported
- empty result is `[]`, not an error

**GET one** (`GET /orders/{id}`)
- 200 + model for an existing id
- 404 for a missing id. 400/404/422 for malformed ids (`0`, `-1`, `abc`, huge numbers), as documented.

**POST create**
- 201 (or 200 as documented), body echoes input (`assert_subset(payload, body)`) and has a server-generated `id`
- the created item can be read back with GET (on stateful APIs)
- `Location` header, if the API promises one
- missing required field → 400/422, wrong type → 400/422, duplicate unique field → 409
- extra or unknown fields: ignored or rejected, as documented

**PUT full update**
- 200/204, values replaced, read-back confirms
- omitted fields: cleared or error, as documented
- 404 for a missing id

**PATCH partial update**
- only sent fields change. Compare the other fields with their pre-update values.

**DELETE**
- 200/204, then GET → 404
- deleting again → 404 (or 204 if documented as idempotent)

**Every endpoint**
- unauthenticated → 401, insufficient role → 403 (see §4)
- wrong HTTP method → 405
- response time under budget (`assert_response_time`)

## 3. Negative-input matrix

Use `parametrize` with `ids` so the report reads well:

```python
@pytest.mark.negative
@pytest.mark.parametrize("field, value, why", [
    ("email", "not-an-email", "invalid format"),
    ("email", "", "empty"),
    ("qty", 0, "below minimum"),
    ("qty", -1, "negative"),
    ("qty", "two", "wrong type"),
    ("sku", None, "null required field"),
    ("name", "x" * 10_001, "too long"),
], ids=lambda v: v if isinstance(v, str) and len(v) < 30 else None)
def test_create_order_rejects_invalid_field(orders_api, field, value, why):
    r = orders_api.create(order_payload(**{field: value}))
    assert_status(r, 422)
```

Also consider: a missing body, a non-JSON body with a JSON content type, unicode/emoji, leading/trailing whitespace, SQL/script-looking strings (these should be stored as plain text or rejected, never cause a 500). **Any 5xx in a negative test is a bug worth reporting.** The API should reject bad input with a 4xx.

## 4. Auth and permissions matrix

- no credentials → 401
- malformed or expired token → 401
- valid token, wrong role → 403
- user A cannot read, modify or delete user B's resource → 403 or 404 (IDOR check, high-value security test)
- token in the wrong place (query vs header) is not accepted, if that's the rule

Fixtures: an `anonymous_client` (no token) and one client per role, function-scoped when the test changes headers.

## 5. Data-driven tests

Static cases go in `data/test_data.json` (loaded with `data.loader.load_json`) when non-developers maintain them or there are many. Otherwise inline `parametrize` is clearer. Generated payloads come from factories. Never reuse a fixed email or username across runs on a stateful API. Use `fake.unique`.

## 6. End-to-end flows

Chain the steps a real user takes: register → login → create → read → update → delete → verify gone. Pass outputs to the next step (token, id). One e2e test per important business flow is plenty. Keep the detailed checks in focused tests. If the target is a fake or non-persistent API (such as jsonplaceholder), run the flow against a stateful mock (`references/mocking.md`) and say so.

## 7. Performance checks

`assert_response_time(r, max_seconds)` gives a coarse budget per request. Mark these `perf` and keep them out of blocking CI stages, because shared environments are noisy. Real load testing (many concurrent users) belongs in a dedicated tool such as Locust or k6. Suggest one rather than faking load with loops in pytest.

## 8. Avoiding flaky tests

- Each test creates what it needs (fixtures with teardown). Never depend on another test's leftovers or on test order. xdist runs tests in parallel and in any order.
- Don't assert on values that change: timestamps, generated ids, list order (unless sorting is the feature), total counts on shared data.
- Use the client's timeout and retries for transient 502/503/504. Never auto-retry POST: it isn't idempotent and could create duplicates.
- For eventual consistency, poll with a short deadline instead of `sleep(5)`.

## 9. File layout and naming

- `tests/test_<resource>.py` per resource. Optionally `tests/test_contract.py`, `tests/test_auth.py`, `tests/test_e2e_<flow>.py` for cross-cutting suites. Use classes (`class TestCreateOrder:`) to group when a file grows.
- Test names state behaviour and expectation: `test_delete_order_twice_returns_404`.
- Keep test bodies to Arrange → Act → Assert: no URL building, no raw `requests` calls, no `print` debugging (the client logs requests and responses).
