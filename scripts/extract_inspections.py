"""Download the restaurant inspections table from NYC Open Data, check it and save it."""
import os
import time
from datetime import date

import fsspec
import pandas as pd
import requests
from dotenv import load_dotenv

# The dataset's web address. "43nn-pn8j" is its ID on NYC Open Data.
URL = "https://data.cityofnewyork.us/resource/43nn-pn8j.json"

# Read the settings from our .env file
load_dotenv()

# Where we save our files. Without a RAW_FOLDER line in .env, we use the laptop
RAW_FOLDER = os.getenv("RAW_FOLDER", "data/raw")

# How many rows we take in one page
PAGE_SIZE = 50000

# How often we try one request, and how often we try the whole download
MAX_REQUEST_TRIES = 4
MAX_DOWNLOAD_TRIES = 3

# These problems can go away by themselves, so it makes sense to try again
TEMPORARY_ERRORS = ["no answer", 202, 408, 429, 500, 502, 503, 504]

# A normal table has about 296,000 rows, so fewer than this is suspicious
MIN_ROWS = 250000

# Our project cannot work without these columns
NEEDED_COLUMNS = [
    "camis", "bbl", "inspection_date", "inspection_type",
    "score", "violation_code", "critical_flag",
    "dba", "building", "street", "boro",
]


def ask_city(params, headers):
    """Send one request to the city. Try again if the problem is temporary."""
    wait = 5

    for attempt in range(1, MAX_REQUEST_TRIES + 1):
        # 1. Send the request
        try:
            response = requests.get(URL, headers=headers, params=params, timeout=60)
            status = response.status_code
        except requests.exceptions.RequestException:
            status = "no answer"

        # 2. 200 means that it worked
        if status == 200:
            return response.json()

        # 3. Stop at once if trying again cannot help
        if status not in TEMPORARY_ERRORS:
            raise SystemExit(f"Stopped: the city sent error {status}. {response.text}")

        # 4. Wait before the next try, and double the waiting time
        print(f"Try {attempt} failed ({status})")
        if attempt < MAX_REQUEST_TRIES:
            print(f"Waiting {wait} seconds")
            time.sleep(wait)
            wait = wait * 2

    raise SystemExit(f"Stopped: the request failed {MAX_REQUEST_TRIES} times. Run the script again later.")


def count_rows(headers):
    """Ask the city how many rows the table has right now."""
    answer = ask_city({"$select": "count(*)"}, headers)
    return int(answer[0]["count"])


def download_pages(headers):
    """Download the whole table, one page at a time."""
    all_rows = []
    offset = 0

    while True:
        # 1. Ask for the next page, always in the same order
        params = {
            "$select": "*, :id",
            "$order": ":id",
            "$limit": PAGE_SIZE,
            "$offset": offset,
        }
        page = ask_city(params, headers)

        # 2. An empty page means that we have everything, so we stop
        if len(page) == 0:
            break

        # 3. Keep the rows of this page
        all_rows.extend(page)
        print("Rows so far:", len(all_rows))

        # 4. Skip these rows in the next request
        offset = offset + PAGE_SIZE

    return pd.DataFrame(all_rows)


def download_complete_table(headers):
    """Download the table, and try again if it is not complete."""
    for attempt in range(1, MAX_DOWNLOAD_TRIES + 1):
        # 1. Count before, download, count after
        count_before = count_rows(headers)
        table = download_pages(headers)
        count_after = count_rows(headers)

        # 2. How many different rows do we have?
        our_count = table[":id"].nunique()
        print("City before:", count_before, "| We have:", our_count, "| City after:", count_after)

        # 3. All three numbers must be the same
        if count_before == our_count and our_count == count_after:
            return table

        print(f"Download {attempt} is not complete")

    raise SystemExit(f"Stopped: {MAX_DOWNLOAD_TRIES} downloads were not complete. Nothing was saved.")


def check_table(table):
    """Stop if the table is complete but still looks wrong."""
    # 1. Is the table much smaller than normal?
    if len(table) < MIN_ROWS:
        raise SystemExit(f"Stopped: only {len(table)} rows, we expect at least {MIN_ROWS}. Nothing was saved.")

    # 2. Is a column missing that we need?
    for column in NEEDED_COLUMNS:
        if column not in table.columns:
            raise SystemExit(f"Stopped: the column {column} is missing. Nothing was saved.")

    print("All checks passed")


def save_table(table):
    """Save the table in a folder with today's date. A second run on the same day replaces the file."""
    file_path = f"{RAW_FOLDER}/inspections/date={date.today()}/inspections.parquet"
    with fsspec.open(file_path, "wb") as file:
        table.to_parquet(file, index=False)
    print("Saved:", file_path)


def main():
    # 1. Get our token, and show where we save
    print("We save to:", RAW_FOLDER)
    token = os.getenv("SOCRATA_APP_TOKEN")
    if not token:
        raise SystemExit("SOCRATA_APP_TOKEN is missing. Add it to your .env file.")
    headers = {"X-App-Token": token}

    # 2. Download, check, save. If one step fails, the next one never runs
    table = download_complete_table(headers)
    check_table(table)
    save_table(table)


if __name__ == "__main__":
    main()