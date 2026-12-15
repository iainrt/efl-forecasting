import os
from pathlib import Path

from dotenv import load_dotenv


# Project directories
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"

# Environment variables
load_dotenv(BASE_DIR / ".env")

API_FOOTBALL_KEY = os.getenv("API_FOOTBALL_KEY")

API_FOOTBALL_BASE_URL = os.getenv(
    "API_FOOTBALL_BASE_URL",
    "https://v3.football.api-sports.io",
)

if not API_FOOTBALL_KEY:
    raise ValueError("API_FOOTBALL_KEY is missing from .env")

# API settings
API_TIMEOUT = 30

# EFL league IDs
LEAGUES = {
    "championship": 40,
    "league_one": 41,
    "league_two": 42,
}

# Historical data settings
FIRST_HISTORICAL_SEASON = 2011
LAST_HISTORICAL_SEASON = 2025

HISTORICAL_SEASONS = range(
    FIRST_HISTORICAL_SEASON,
    LAST_HISTORICAL_SEASON + 1,
)

CURRENT_SEASON = 2026

# Database configuration

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "efl_forecasting")
DB_USER = os.getenv("DB_USER", "efl_user")
DB_PASSWORD = os.getenv("DB_PASSWORD")

TEST_DB_HOST = os.getenv(
    "TEST_DB_HOST",
    "localhost",
)

TEST_DB_PORT = int(
    os.getenv("TEST_DB_PORT", "5432")
)

TEST_DB_NAME = os.getenv(
    "TEST_DB_NAME",
    "efl_forecasting_test",
)

TEST_DB_USER = os.getenv(
    "TEST_DB_USER",
    "efl_test_user",
)

TEST_DB_PASSWORD = os.getenv(
    "TEST_DB_PASSWORD"
)

# API resilience and request management

API_MAX_ATTEMPTS = int(
    os.getenv("API_MAX_ATTEMPTS", "4")
)

API_BACKOFF_BASE = float(
    os.getenv("API_BACKOFF_BASE", "2.0")
)

API_BACKOFF_MAX = float(
    os.getenv("API_BACKOFF_MAX", "60.0")
)

API_RETRY_JITTER = float(
    os.getenv("API_RETRY_JITTER", "1.0")
)

API_MIN_REQUEST_INTERVAL = float(
    os.getenv("API_MIN_REQUEST_INTERVAL", "0.5")
)

API_RATE_LIMIT_WAIT = float(
    os.getenv("API_RATE_LIMIT_WAIT", "60.0")
)

API_DAILY_QUOTA_RESERVE = int(
    os.getenv("API_DAILY_QUOTA_RESERVE", "50")
)

API_MAX_SERVER_WAIT = float(
    os.getenv("API_MAX_SERVER_WAIT", "300.0")
)