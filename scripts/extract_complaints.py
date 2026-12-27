"""Download the food complaints from NYC Open Data (311), check them and save them.

First run: everything. After that: only the rows that changed.
"""
import os
import time
from datetime import date

import fsspec
import pandas as pd
import requests
from dotenv import load_dotenv

# The dataset's web address. "erm2-nwe9" is its ID on NYC Open Data.
URL = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"

# We only want these two complaint types
TYPE_FILTER = "complaint_type in ('Food Establishment', 'Food Poisoning')"

# Read the settings from our .env file
load_dotenv()

# Where we save our files. Without a RAW_FOLDER line in .env, we use the laptop
RAW_FOLDER = os.getenv("RAW_FOLDER", "data/raw")

# Full downloads and changes stay apart
FULL_FOLDER = f"{RAW_FOLDER}/complaints/full"
CHANGES_FOLDER = f"{RAW_FOLDER}/complaints/changes"

# How many days we look back before the watermark, for rows that arrive late
LOOKBACK_DAYS = 3

# After this many days we download everything again
FULL_REFRESH_DAYS = 28

# How many rows we take in one page
PAGE_SIZE = 50000

# How often we try one request, and how often we try the whole download
MAX_REQUEST_TRIES = 4
MAX_DOWNLOAD_TRIES = 3

# These problems can go away by themselves, so it makes sense to try again
TEMPORARY_ERRORS = ["no answer", 202, 408, 429, 500, 502, 503, 504]

# A full download has about 98,000 rows, so fewer than this is suspicious
MIN_FULL_ROWS = 90000

# Our project cannot work without these columns
NEEDED_COLUMNS = [
    "unique_key", "created_date", "complaint_type", "descriptor",
    "location_type", "bbl", "incident_address",
    "latitude", "longitude", ":updated_at",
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


def count_rows(row_filter, headers):
    """Ask the city how many rows match our filter right now."""
    answer = ask_city({"$select": "count(*)", "$where": row_filter}, headers)
    return int(answer[0]["count"])


def download_pages(row_filter, headers):
    """Download all rows that match our filter, one page at a time."""
    all_rows = []
    offset = 0

    while True:
        # 1. Ask for the next page, always in the same order
        params = {
            "$select": "*, :id, :updated_at",
            "$where": row_filter,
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


def download_complete_table(row_filter, headers):
    """Download the rows, and try again if they are not complete."""
    for attempt in range(1, MAX_DOWNLOAD_TRIES + 1):
        # 1. Count before. The lookback always finds some rows, so 0 means that something is wrong
        count_before = count_rows(row_filter, headers)
        if count_before == 0:
            raise SystemExit("Stopped: the city has 0 rows for our filter. Nothing was saved.")

        # 2. Download, count after
        table = download_pages(row_filter, headers)
        count_after = count_rows(row_filter, headers)

        # 3. How many rows and how many different complaints do we have?
        our_rows = len(table)
        our_count = 0
        if our_rows > 0:
            our_count = table["unique_key"].nunique()
        print("City before:", count_before, "| We have:", our_count, "| City after:", count_after)

        # 4. All numbers must be the same
        if count_before == our_count and our_count == our_rows and our_count == count_after:
            return table

        print(f"Download {attempt} is not complete")

    raise SystemExit(f"Stopped: {MAX_DOWNLOAD_TRIES} downloads were not complete. Nothing was saved.")


def check_columns(table):
    """Stop if a column is missing that we need."""
    for column in NEEDED_COLUMNS:
        if column not in table.columns:
            raise SystemExit(f"Stopped: the column {column} is missing. Nothing was saved.")

    print("All needed columns are there")


def save_table(table, main_folder, today):
    """Save the table in a folder with today's date. A second run on the same day replaces the file."""
    file_path = f"{main_folder}/date={today}/complaints.parquet"
    with fsspec.open(file_path, "wb") as file:
        table.to_parquet(file, index=False)
    print("Saved:", file_path)


def list_dates(main_folder, today):
    """List the dates that we have in this folder, oldest first. Today does not count."""
    dates = []

    # 1. Find all our files, on the laptop or in Azure
    file_system, path = fsspec.url_to_fs(main_folder)
    files = file_system.glob(f"{path}/date=*/complaints.parquet")

    # 2. Take the date out of each path: ".../date=2026-12-27/complaints.parquet"
    for file_path in files:
        folder_name = file_path.split("/")[-2]
        folder_date = date.fromisoformat(folder_name.replace("date=", ""))
        if folder_date < today:
            dates.append(folder_date)

    return sorted(dates)


def read_our_rows(last_full_date, today):
    """Read the last full file and all the changes after it. We only need two columns."""
    columns = ["unique_key", ":updated_at"]

    # 1. The last full file
    full_file = f"{FULL_FOLDER}/date={last_full_date}/complaints.parquet"
    with fsspec.open(full_file, "rb") as file:
        tables = [pd.read_parquet(file, columns=columns)]

    # 2. Every changes file that came after it
    for changes_date in list_dates(CHANGES_FOLDER, today):
        if changes_date > last_full_date:
            changes_file = f"{CHANGES_FOLDER}/date={changes_date}/complaints.parquet"
            with fsspec.open(changes_file, "rb") as file:
                tables.append(pd.read_parquet(file, columns=columns))

    # 3. Put them under each other
    return pd.concat(tables)


def run_full(headers, today):
    """Download everything, check it and save it."""
    print("Full download")
    table = download_complete_table(TYPE_FILTER, headers)

    # Is the table much smaller than normal?
    if len(table) < MIN_FULL_ROWS:
        raise SystemExit(f"Stopped: only {len(table)} rows, we expect at least {MIN_FULL_ROWS}. Nothing was saved.")

    check_columns(table)
    save_table(table, FULL_FOLDER, today)


def run_changes(last_full_date, headers, today):
    """Download only the rows that changed, then compare our total with the city's total."""
    # 1. Find the watermark: the newest update that we already have
    our_rows = read_our_rows(last_full_date, today)
    watermark = pd.to_datetime(our_rows[":updated_at"].max())

    # 2. Go back a few days, because some rows can arrive late
    start = watermark - pd.Timedelta(days=LOOKBACK_DAYS)
    start_text = start.strftime("%Y-%m-%dT%H:%M:%S")
    print("Watermark:", watermark)
    print("We download everything updated since:", start_text)

    # 3. Download, check, save
    row_filter = f"{TYPE_FILTER} and :updated_at >= '{start_text}'"
    changes = download_complete_table(row_filter, headers)
    check_columns(changes)
    save_table(changes, CHANGES_FOLDER, today)

    # 4. Count our different complaints, old and new together
    all_keys = pd.concat([our_rows["unique_key"], changes["unique_key"]])
    our_total = all_keys.nunique()
    city_total = count_rows(TYPE_FILTER, headers)
    print("Our total:", our_total, "| City total:", city_total)

    # 5. If the totals differ, a row was deleted or we missed one, so we download everything
    if our_total != city_total:
        print("The totals are different")
        run_full(headers, today)


def main():
    # 1. Get our token, and show where we save
    print("We save to:", RAW_FOLDER)
    token = os.getenv("SOCRATA_APP_TOKEN")
    if not token:
        raise SystemExit("SOCRATA_APP_TOKEN is missing. Add it to your .env file.")
    headers = {"X-App-Token": token}

    # 2. Take the date once, so it stays the same if we run over midnight
    today = date.today()

    # 3. When was our last full download, before today?
    full_dates = list_dates(FULL_FOLDER, today)

    # 4. Never: download everything
    if len(full_dates) == 0:
        print("We have no full file from before today")
        run_full(headers, today)
        return

    # 5. Long ago: download everything again. Otherwise: only the changes
    last_full_date = full_dates[-1]
    days_since_full = (today - last_full_date).days
    print("Days since the last full download:", days_since_full)

    if days_since_full >= FULL_REFRESH_DAYS:
        run_full(headers, today)
    else:
        run_changes(last_full_date, headers, today)


if __name__ == "__main__":
    main()