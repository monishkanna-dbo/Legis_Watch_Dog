import requests
import time
from app.config.settings import BASE_URL, MAX_BILLS


def get_latest_bills():
    """Fetch the latest UK Parliament bills, paginating until MAX_BILLS is reached."""
    all_bills = []
    page = 1

    while len(all_bills) < MAX_BILLS:
        response = requests.get(
            f"{BASE_URL}/Bills",
            params={
                "SortOrder": "DateUpdatedDescending",
                "Page": page,
                "Take": 50,
            },
            timeout=20,
        )
        response.raise_for_status()

        items = response.json().get("items", [])
        if not items:
            break

        all_bills.extend(items)
        page += 1
        time.sleep(0.2)

    return all_bills[:MAX_BILLS]