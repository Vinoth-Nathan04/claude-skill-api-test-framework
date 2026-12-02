"""
CONFIG: the ONLY place that knows URLs, credentials and timeouts.
Switch environments by editing .env (or setting env vars in CI) - zero code changes.
Real environment variables win over .env values.
"""
import os

from dotenv import load_dotenv

load_dotenv()

ENV = os.getenv("ENV", "dev")
BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

# Auth: AUTH_SCHEME = bearer | api_key | basic | none
AUTH_SCHEME = os.getenv("AUTH_SCHEME", "bearer").lower()
API_TOKEN = os.getenv("API_TOKEN", "")
API_KEY_HEADER = os.getenv("API_KEY_HEADER", "X-API-Key")
BASIC_USER = os.getenv("BASIC_USER", "")
BASIC_PASSWORD = os.getenv("BASIC_PASSWORD", "")

TIMEOUT = float(os.getenv("TIMEOUT", "15"))
RETRIES = int(os.getenv("RETRIES", "2"))
MAX_RESPONSE_TIME = float(os.getenv("MAX_RESPONSE_TIME", "3"))
VERIFY_SSL = os.getenv("VERIFY_SSL", "true").lower() != "false"

# Guard rail: tests marked `destructive` are skipped unless this is true.
ALLOW_DESTRUCTIVE = os.getenv("ALLOW_DESTRUCTIVE", "false").lower() == "true"
