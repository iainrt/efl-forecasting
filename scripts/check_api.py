import os

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_FOOTBALL_KEY")
BASE_URL = os.getenv("API_FOOTBALL_BASE_URL")

if not API_KEY or not BASE_URL:
    raise ValueError("Missing API-Football environment variables")


def main():
    headers = {
        "x-apisports-key": API_KEY
    }

    response = requests.get(
        f"{BASE_URL}/status",
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    if data.get("errors"):
        print("API-Football returned an error:", data["errors"])
        return

    status = data["response"]
    subscription = status["subscription"]
    usage = status["requests"]

    print("API-Football connection successful")
    print(f"Subscription: {subscription['plan']}")
    print(f"Active: {subscription['active']}")
    print(f"Expiry: {subscription['end']}")
    print(f"Requests used today: {usage['current']}")
    print(f"Daily request limit: {usage['limit_day']}")


if __name__ == "__main__":
    main()