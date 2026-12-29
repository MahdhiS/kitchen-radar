"""Load the newest inspections file from Azure into the bronze table in Databricks."""
import os

import fsspec
import pandas as pd
from databricks import sql
from databricks.sdk import WorkspaceClient
from dotenv import load_dotenv

# Read the settings from our .env file
load_dotenv()

# Where our raw files are. Without a RAW_FOLDER line in .env, they are on the laptop
RAW_FOLDER = os.getenv("RAW_FOLDER", "data/raw")
# Where the file goes in Databricks. Every load replaces it, because Azure keeps the old ones
VOLUME_FILE = "/Volumes/kitchen_radar/bronze/files/inspections.parquet"
# The table that dbt reads
BRONZE_TABLE = "kitchen_radar.bronze.inspections"


def find_newest_date():
    """Find the date of the newest inspections file."""
    # 1. Find all our files, on the laptop or in Azure
    file_system, path = fsspec.url_to_fs(RAW_FOLDER)
    files = file_system.glob(f"{path}/inspections/date=*/inspections.parquet")

    # 2. Without a file there is nothing to load
    if len(files) == 0:
        raise SystemExit(f"Stopped: there is no inspections file in {RAW_FOLDER}")

    # 3. The date is in the path, so the last path in the sorted list is the newest
    newest_file = sorted(files)[-1]

    # [
    # "date=2026-12-25/inspections.parquet",
    # "date=2026-12-26/inspections.parquet",
    # "date=2026-12-27/inspections.parquet"
    # ]

    # 4. Take the date out of the path: ".../date=2026-12-27/inspections.parquet"
    folder_name = newest_file.split("/")[-2]
    return folder_name.replace("date=", "")


def count_file_rows(file_path):
    """Count the rows in our raw file. One column is enough for that."""
    with fsspec.open(file_path, "rb") as file:
        table = pd.read_parquet(file, columns=["camis"])
    return len(table)

def copy_to_databricks(file_path):
    """Copy our raw file into the volume."""
    # WorkspaceClient finds DATABRICKS_HOST and DATABRICKS_TOKEN by itself
    client = WorkspaceClient()
    with fsspec.open(file_path, "rb") as file:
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

def replace_bronze_table(load_date):
    """Build the bronze table again from the file in the volume. Every row gets the date of its file."""
    run_sql(f"""
        CREATE OR REPLACE TABLE {BRONZE_TABLE} AS
        SELECT *, DATE '{load_date}' AS load_date
        FROM parquet.`{VOLUME_FILE}`
    """)


def main():
    # 1. Which file is the newest, and how many rows does it have?
    load_date = find_newest_date()
    raw_file = f"{RAW_FOLDER}/inspections/date={load_date}/inspections.parquet"
    raw_rows = count_file_rows(raw_file)
    print("Newest file:", raw_file)
    print("Rows in the file:", raw_rows)

        # 2. Copy the file to Databricks, and count the rows of the copy
    copy_to_databricks(raw_file)
    answer = run_sql(f"SELECT count(*) FROM parquet.`{VOLUME_FILE}`")
    copy_rows = answer[0][0]
    print("Rows in the copy:", copy_rows)

        # 3. If the counts differ, stop. Last week's table stays as it is
    if copy_rows != raw_rows:
        raise SystemExit("Stopped: the copy is not complete. The bronze table was not changed.")

    # 4. The copy is complete, so now we replace the table
    replace_bronze_table(load_date)
    answer = run_sql(f"SELECT count(*) FROM {BRONZE_TABLE}")
    print("Rows in the bronze table:", answer[0][0])


if __name__ == "__main__":
    main()