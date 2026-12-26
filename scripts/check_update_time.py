"""Check when the city last rewrote the inspections table."""
import os

import pandas as pd
import requests
from dotenv import load_dotenv

URL = "https://data.cityofnewyork.us/resource/43nn-pn8j.json"


def main():
    # 1. Read our token from the .env file
    load_dotenv()
    headers = {"X-App-Token": os.getenv("SOCRATA_APP_TOKEN")}

    # 2. Ask the city for the row count, and the earliest and latest update time
    params = {
        "$select": "count(*) as total_rows, min(:updated_at) as earliest, max(:updated_at) as latest"
    }
    response = requests.get(URL, headers=headers, params=params, timeout=60)
    response.raise_for_status()
    answer = response.json()[0]

    # 3. Change the text into real times (the city sends them in UTC)
    earliest = pd.to_datetime(answer["earliest"])
    latest = pd.to_datetime(answer["latest"])

    # 4. Show the times in UTC and in Sri Lanka time
    print("Rows:", answer["total_rows"])
    print("UTC:      ", earliest, "to", latest)
    print("Sri Lanka:", earliest.tz_convert("Asia/Colombo"), "to", latest.tz_convert("Asia/Colombo"))
    print("Minutes:", round((latest - earliest).total_seconds() / 60, 4))


if __name__ == "__main__":
    
    main()