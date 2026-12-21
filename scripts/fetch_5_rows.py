"""Fetch 5 rows from NYC's restaurant inspection data, to prove the API and token work."""
import os

import requests
from dotenv import load_dotenv

# The dataset's web address. "43nn-pn8j" is its ID on NYC Open Data.
URL = "https://data.cityofnewyork.us/resource/43nn-pn8j.json"


def main():
    # 1. read .env, so the token becomes available to Python
    load_dotenv()
    token = os.getenv("SOCRATA_APP_TOKEN")

    # 2. stop early with a clear message if the token is missing
    if not token:
        raise SystemExit("SOCRATA_APP_TOKEN is missing. Add it to your .env file.")

    # 3. the token goes in a header: it tells the city which app is asking
    headers = {"X-App-Token": token}

    # 4. "$limit" asks for only 5 rows
    params = {"$limit": 5}

    # 5. send the request, and give up after 30 seconds if the city doesn't answer
    response = requests.get(URL, 
                            headers=headers, 
                            params=params, 
                            timeout=30)

    # 6. stop here if the city answered with an error, for example 429 Too Many Requests
    response.raise_for_status()

    # 7. turn the JSON text into a Python list, with one dictionary per row
    rows = response.json()
    print("Got", len(rows), "rows")

    # 8. print a few fields from each row (.get gives None if a field is missing)
    for row in rows:
        print(row.get("camis"), "|", row.get("dba"), "|", row.get("inspection_date"), "|", row.get("score"))


# 9. run main() only when this file is run directly, not when another file imports it
if __name__ == "__main__":
    main()