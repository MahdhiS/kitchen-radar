"""Check how late rows arrive, by comparing an old download with a newer full download."""
import pandas as pd

OLD_FILE = "data/complaints_311_profile.csv"
NEW_FILE = "data/raw/complaints/full/date=2026-12-27/complaints.parquet"
OUR_TYPES = ["Food Establishment", "Food Poisoning"]


def main():
    # 1. Load both files. We only need these columns
    old = pd.read_csv(OLD_FILE, dtype=str, usecols=["unique_key", "complaint_type", ":updated_at"])
    old = old[old["complaint_type"].isin(OUR_TYPES)]
    new = pd.read_parquet(NEW_FILE, columns=["unique_key", ":updated_at"])

    # 2. Make real dates, and give the two date columns clear names
    old["old_update"] = pd.to_datetime(old[":updated_at"])
    new["new_update"] = pd.to_datetime(new[":updated_at"])
    old = old[["unique_key", "old_update"]]
    new = new[["unique_key", "new_update"]]

    # 3. How far did we have the data in the old file?
    watermark = old["old_update"].max()
    print("Rows in the old file:", len(old))
    print("Rows in the new file:", len(new))
    print("Watermark of the old file:", watermark)

    # 4. Which rows should have been in the old file? Everything updated up to the watermark
    should_be_there = new[new["new_update"] <= watermark]
    print("Rows that should have been in the old file:", len(should_be_there))

    # 5. Put the old update time next to the new one. It is empty if the old file did not have the row
    both = should_be_there.merge(old, on="unique_key", how="left")

    # 6. A row is late if it was missing, or if the old file only had an older version
    missing = both["old_update"].isna()
    older_version = both["old_update"] < both["new_update"]
    late = both[missing | older_version].copy()
    print("Late rows:", len(late))

    # 7. How many days of lookback did we need to catch them?
    if len(late) > 0:
        needed_window = watermark - late["new_update"]
        late["needed_days"] = (needed_window.dt.total_seconds() / 86400).round(4)
        late = late.sort_values("needed_days", ascending=False)
        print("Longest window that we needed, in days:", late["needed_days"].max())
        print(late.head(10).to_string())


if __name__ == "__main__":
    main()
