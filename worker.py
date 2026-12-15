"""Fetch low-stock items from the API and write a reorder CSV."""

import csv
import os
import time
from pathlib import Path

import requests

API_URL = os.environ.get("API_URL", "http://127.0.0.1:5050")
OUTPUT_FILE = Path(__file__).with_name("reorder.csv")
ATTEMPTS = 5
RETRY_DELAY_SECONDS = 1


def fetch_low_stock():
    last_error = None
    for attempt in range(ATTEMPTS):
        try:
            response = requests.get(f"{API_URL.rstrip('/')}/low-stock", timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as error:
            last_error = error
            if attempt < ATTEMPTS - 1:
                time.sleep(RETRY_DELAY_SECONDS)

    raise RuntimeError(f"Could not fetch low-stock items from {API_URL}") from last_error


def write_reorder_report(items):
    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=["sku", "name", "qty"])
        writer.writeheader()
        writer.writerows(items)
    return OUTPUT_FILE


def main():
    items = fetch_low_stock()
    output_path = write_reorder_report(items)
    print(f"Wrote {len(items)} low-stock item(s) to {output_path}")


if __name__ == "__main__":
    main()