# API Test Suite (Python + requests + pytest)

## Setup
```bash
python -m venv venv
# Windows: .\venv\Scripts\Activate.ps1     macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then edit BASE_URL and auth values
```

## Layers
| Layer | Folder | Job |
|---|---|---|
| Config | `config/settings.py` | URLs, credentials, timeouts from `.env` |
| Core | `core/api_client.py` | one Session, auth, retries, logging, timeout |
| Services | `services/` | one class per resource (`OrdersAPI.get_by_id`) |
| Schemas | `schemas/` | pydantic models + JSON schemas (contracts) |
| Data | `data/` | Faker factories + JSON test data |
| Utils | `utils/assertions.py` | assertions with helpful failure messages |
| Tests | `tests/` | Arrange -> Act -> Assert only |

## Run
```bash
pytest                              # everything; HTML report in reports/report.html
pytest -m smoke                     # critical checks only
pytest -m mock                      # no network needed
pytest -m "regression and not perf"
pytest -k orders                    # names containing 'orders'
pytest -n 4                         # parallel
pytest --lf                         # rerun last failures
pytest --collect-only -q            # list tests without running
```

Tests marked `destructive` (create/update/delete) are skipped unless `ALLOW_DESTRUCTIVE=true`.
Never enable that against production.
