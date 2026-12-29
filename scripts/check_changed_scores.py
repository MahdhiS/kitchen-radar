"""Check how many inspections got a different score between two of our files."""
import os

import fsspec
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
RAW_FOLDER = os.getenv("RAW_FOLDER", "data/raw")

OLD_FILE = "data/inspections_profile.csv"
NEW_FILE = f"{RAW_FOLDER}/inspections/date=2026-12-28/inspections.parquet"

# These three columns together are one inspection
INSPECTION = ["camis", "inspection_date", "inspection_type"]


def main():
    # 1. Load the score of every inspection from both files
    old = pd.read_csv(OLD_FILE, dtype=str, usecols=INSPECTION + ["score"])
    with fsspec.open(NEW_FILE, "rb") as file:
        new = pd.read_parquet(file, columns=INSPECTION + ["score"])

    # 2. Keep one row for each inspection, and only inspections with a score
    old = old.dropna().drop_duplicates(subset=INSPECTION)
    new = new.dropna().drop_duplicates(subset=INSPECTION)

    # 3. Put the old and the new score of the same inspection next to each other
    both = old.merge(new, on=INSPECTION, suffixes=("_old", "_new"))
    print("Inspections in both files:", len(both))

    # 4. How many have a different score now?
    both["score_old"] = both["score_old"].astype(int)
    both["score_new"] = both["score_new"].astype(int)
    changed = both[both["score_old"] != both["score_new"]]
    print("Inspections with a different score:", len(changed))

    # 5. In how many did the label change? (28 or more in one file, less than 28 in the other)
    bad_before = changed["score_old"] >= 28
    bad_now = changed["score_new"] >= 28
    print("Inspections with a different label:", (bad_before != bad_now).sum())

    # 6. Look at some of them
    print(changed.head(10).to_string())


if __name__ == "__main__":
    main()