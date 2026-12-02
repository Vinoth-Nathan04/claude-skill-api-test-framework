---
name: api-test-framework
description: Build, extend and run automated REST API test suites in Python with pytest + requests, using a layered framework (config, HTTP client, service objects, pydantic/JSON-schema contracts, test-data factories, readable assertions, mocks, CI). Use this skill whenever the user wants to test an API or endpoint, set up or scaffold an API automation framework, turn an OpenAPI/Swagger spec, Postman collection, curl command or API docs into tests, add coverage for a new endpoint or resource, write contract/schema, negative, auth, data-driven, mock or performance tests for an HTTP API, or add API tests to CI — even if they don't say "framework" or "pytest" (e.g. "write tests for our /orders endpoint", "automate QA for this REST API", "check this API returns the right fields").
---

# API test framework (pytest + requests)

This skill helps you build API test suites that a QA team can keep running for years: tests that read as plain Arrange → Act → Assert, fail with messages that explain what broke, and survive changes to URLs, auth and environments without touching hundreds of files.

The design is layered. Each layer has one job, so a change in one place (a new base URL, a switch from Bearer tokens to API keys, a renamed field) is fixed in one file:

| Layer | Folder | Job |
|---|---|---|
| Config | `config/settings.py` | Base URLs, tokens, timeouts from `.env` / env vars. Only place that knows them. |
| Core | `core/api_client.py` | One `requests.Session`: URL joining, default headers, auth, timeout, retries, logging. |
| Services | `services/` | One class per resource (`OrdersAPI(BaseService)`); tests call `orders.get_by_id(1)`, never build URLs. |
| Schemas | `schemas/` | pydantic models (and/or JSON Schema) describing response contracts. |
| Data | `data/` | Faker factories with `**overrides` for fresh payloads; JSON files for data-driven cases. |
| Utils | `utils/assertions.py` | Assertions whose failure message shows method, URL, status and body. |
| Tests | `tests/` | `conftest.py` fixtures + test files grouped by resource, tagged with markers. |

A complete working template of this design is in `assets/template/`. Read the template files before writing code so your additions match them.

## Step 1: Work out the situation

**Existing test framework in the repo?** Look for `conftest.py`, `pytest.ini`/`pyproject.toml`, a client class and service/helper modules. If one exists, follow *its* conventions (names, fixtures, assertion helpers, markers), even if they differ from this skill's template. Consistency within a codebase is worth more than the "ideal" layout. Only suggest structural changes; don't rewrite a working framework unasked.

**No framework yet?** Scaffold one:

```bash
python <skill-dir>/scripts/scaffold.py <target-dir>
```

It copies the template and never overwrites existing files. It prints what it created and what it skipped. Then adapt `.env.example`, `config/settings.py` and the auth in `core/api_client.py` to the real API.

**A different stack** (JavaScript, Java, httpx, a non-pytest runner)? The layering ideas still apply, but don't force a Python framework on them. Use their tools.

## Step 2: Understand the API before writing tests

Collect, from whatever the user gives you (OpenAPI/Swagger file, Postman collection, curl commands, docs page, existing client code, or a live base URL):

- the base URL(s) and environments (dev/staging/prod)
- the auth scheme: Bearer token, API-key header/query, Basic, OAuth2 client-credentials, cookie session. Note how a token is obtained.
- the resources, endpoints, methods, path/query params and request bodies
- the response shapes and the status codes for success and each error
- business rules: required fields, uniqueness, ownership/permissions, state transitions, pagination, rate limits

With an OpenAPI spec, derive services from `paths` (group by first path segment or `tags`), pydantic models from `components/schemas`, and expected error codes from each operation's `responses`. With a Postman collection, folders usually map to services. With curl commands, pull out the method, URL, headers and body.

If something important is unknown (auth, which environment is safe to write to), ask instead of guessing. A wrong guess here makes every test fail.

**Safety: tests that create, update or delete data must not run against production** unless the user explicitly says that's fine. Point write tests at a dev/staging URL, or at mocks. Read-only smoke tests against a live API are fine. The template has a `destructive` marker: tests carrying it are skipped unless `ALLOW_DESTRUCTIVE=true`. Put it on every test that creates, updates or deletes real data, so the default run is always safe.

## Step 3: Build the layers for each resource

For each resource:

1. **Service:** `services/<resource>_api.py` with a class extending `BaseService`, setting `ENDPOINT`. Add a method for each non-CRUD endpoint (`get_orders_of_user`, `cancel`, `search(**filters)`). Services return the raw `requests.Response`, so tests can check status, headers and timing, not only the body.
2. **Schema:** a pydantic model in `schemas/models.py`. Use `ConfigDict(extra="forbid")` when you want a strict contract that also catches *new* unexpected fields (for example a leaked `password`). Leave it off when the API adds fields freely. Use `Field(gt=0)`, `EmailStr`, `Literal[...]` and `field_validator` for business rules.
3. **Data factory:** `<resource>_payload(**overrides)` in `data/factories.py`, using Faker (with `fake.unique` for fields that must be unique), so every run uses fresh data and one test can break exactly one field.
4. **Fixtures:** add a session-scoped service fixture to `tests/conftest.py`. For tests that need an existing record, add a function-scoped fixture that creates it, `yield`s it, and deletes it afterwards. Teardown runs even when the test fails, so the environment stays clean.

## Step 4: Write the tests

Read `references/test-design.md` for the full checklist of what to cover per endpoint (happy path, contract, negative, auth, data-driven, e2e flows, performance) and for the markers to use. The short version:

- **One behaviour per test.** Name tests after the behaviour (`test_create_order_without_sku_returns_422`), not after the step.
- **Use the helpers in `utils/assertions.py`** (`assert_status`, `assert_subset`, `assert_model`, `assert_json_schema`, `assert_response_time`) instead of bare `assert r.status_code == 200`. At 3 AM, "assert 500 == 200" is useless and "Expected 200, got 500 / POST https://…/orders / body={"error":"db down"}" is not.
- **Check what matters, not the whole body.** `assert_subset(payload, r.json())` instead of `==`. Servers add fields over time, and exact-equality tests break for no real reason.
- **Use `@pytest.mark.parametrize`** for input matrices (bad ids, invalid fields, role × permission) instead of copy-pasted tests. Give cases readable `ids=`.
- **Mark every test** (`smoke`, `regression`, `contract`, `negative`, `auth`, `mock`, `e2e`, `perf`) so CI can run subsets.
- **Mock what you can't trigger for real:** 500/503, timeouts, 429, endpoints that don't exist yet, and stateful flows against fake APIs. See `references/mocking.md`.
- **Don't hard-code environment facts** (URLs, tokens, ids that only exist in one environment). Put them in config or test data.

## Step 5: Run, then report honestly

1. `pytest --collect-only -q`: catches import errors and fixture typos without touching the network.
2. `pytest -m mock`: needs no network. These should all pass.
3. `pytest -m smoke`, then the wider suite, against a safe environment.
4. The HTML report goes to `reports/report.html` (pytest-html). For speed: `pytest -n 4` (xdist), and `--lf` to rerun failures.

When something fails, work out which of these it is before "fixing" anything:

- **Test bug:** wrong path, payload or fixture. Fix the test.
- **Environment/data issue:** missing record, expired token, rate limit. Fix the config or data.
- **Real API bug or contract drift:** the API disagrees with its spec or docs. **Don't weaken the assertion to make it pass.** Report it to the user with the request, the response, and what was expected. Optionally mark the test `@pytest.mark.xfail(reason="BUG-123: …", strict=True)` if they want CI green while the bug is open.

In the final message, say what you built, the command to run it, and the actual result (passed/failed/skipped counts). Say plainly if you couldn't run against the real API (no credentials, no network), and which parts were verified only with mocks.

## Adding CI

`assets/template/.github/workflows/api-tests.yml` runs smoke tests first (fail fast), then the rest in parallel, and uploads the HTML report as an artifact. Base URL and token come from repository variables and secrets, never from committed files. For GitLab or Jenkins, keep the same idea: smoke stage, full stage, publish the report.

## Secrets

Tokens live in `.env` (git-ignored) or CI secrets. Only `.env.example`, with placeholder values, is committed. The template client masks `Authorization` and API-key headers in its logs. Keep it that way if you add new auth headers.
