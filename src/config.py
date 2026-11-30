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