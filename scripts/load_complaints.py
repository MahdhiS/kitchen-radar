"""Load our complaints from Azure into the bronze table in Databricks.

Bronze gets the newest full file, and every changes file after it.
"""
import io
import os
from datetime import date

import fsspec
import pandas as pd
from databricks import sql
from databricks.sdk import WorkspaceClient
from dotenv import load_dotenv

# Read the settings from our .env file
load_dotenv()

# Where our raw files are. Without a RAW_FOLDER line in .env, they are on the laptop
RAW_FOLDER = os.getenv("RAW_FOLDER", "data/raw")
FULL_FOLDER = f"{RAW_FOLDER}/complaints/full"
CHANGES_FOLDER = f"{RAW_FOLDER}/complaints/changes"

# Where the file goes in Databricks. Every load replaces it, because Azure keeps the old ones
VOLUME_FILE = "/Volumes/kitchen_radar/bronze/files/complaints.parquet"
# The table that dbt reads
BRONZE_TABLE = "kitchen_radar.bronze.complaints"


def list_dates(main_folder):
    """List the dates that we have in this folder, oldest first."""
    dates = []

    # 1. Find all our files, on the laptop or in Azure
    file_system, path = fsspec.url_to_fs(main_folder)
    files = file_system.glob(f"{path}/date=*/complaints.parquet")

    # 2. Take the date out of each path: ".../date=2026-12-27/complaints.parquet"
    for file_path in files:
        folder_name = file_path.split("/")[-2]
        dates.append(date.fromisoformat(folder_name.replace("date=", "")))

    return sorted(dates)


def read_file(main_folder, file_date):
    """Read one file. Every row gets the date of its file."""
    file_path = f"{main_folder}/date={file_date}/complaints.parquet"
    with fsspec.open(file_path, "rb") as file:
        table = pd.read_parquet(file)

    table["load_date"] = file_date
    print("Rows in", file_path, ":", len(table))
    return table


def read_our_files():
    """Read the newest full file and every changes file after it."""
    # 1. Without a full file there is nothing to start from
    full_dates = list_dates(FULL_FOLDER)
    if len(full_dates) == 0:
        raise SystemExit(f"Stopped: there is no full file in {FULL_FOLDER}")

    # 2. Start with the newest full file
    last_full_date = full_dates[-1]
    tables = [read_file(FULL_FOLDER, last_full_date)]

    # 3. Add the changes that came after it. The full file already has the older ones
    for changes_date in list_dates(CHANGES_FOLDER):
        if changes_date > last_full_date:
            tables.append(read_file(CHANGES_FOLDER, changes_date))

    # 4. Put them under each other
    return pd.concat(tables)


def copy_to_databricks(table):
    """Save the rows as one Parquet file in the volume."""
    # BytesIO is a file in the memory, so we do not need to save it on the laptop first
    file = io.BytesIO(table.to_parquet(index=False))

    # WorkspaceClient finds DATABRICKS_HOST and DATABRICKS_TOKEN by itself
    client = WorkspaceClient()
    client.files.upload(VOLUME_FILE, file, overwrite=True)


def run_sql(query):
    """Run one SQL query in Databricks and give back the rows."""
    with sql.connect(
        server_hostname=os.getenv("DATABRICKS_HOST"),
        http_path=os.getenv("DATABRICKS_HTTP_PATH"),
        access_token=os.getenv("DATABRICKS_TOKEN"),
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()


def replace_bronze_table():
    """Build the bronze table again from the file in the volume."""
    run_sql(f"""
        CREATE OR REPLACE TABLE {BRONZE_TABLE} AS
        SELECT *
        FROM parquet.`{VOLUME_FILE}`
    """)


def main():
    # 1. Read our files, and count the rows
    complaints = read_our_files()
    our_rows = len(complaints)
    print("Rows together:", our_rows)

    # 2. Copy them to Databricks, and count the rows of the copy
    copy_to_databricks(complaints)
    answer = run_sql(f"SELECT count(*) FROM parquet.`{VOLUME_FILE}`")
    copy_rows = answer[0][0]
    print("Rows in the copy:", copy_rows)

    # 3. If the counts differ, stop. Last week's table stays as it is
    if copy_rows != our_rows:
        raise SystemExit("Stopped: the copy is not complete. The bronze table was not changed.")

    # 4. The copy is complete, so now we replace the table
    replace_bronze_table()
    answer = run_sql(f"SELECT count(*) FROM {BRONZE_TABLE}")
    print("Rows in the bronze table:", answer[0][0])


if __name__ == "__main__":
    main()
