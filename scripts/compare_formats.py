"""Compare the size and the reading time of Parquet and CSV, with our own table."""
import time
from pathlib import Path

import pandas as pd

PARQUET_FILE = Path("data/raw/inspections/date=2026-12-26/inspections.parquet")
CSV_FILE = Path("data/compare.csv")


def main():
    # 1. Save the same table as CSV
    table = pd.read_parquet(PARQUET_FILE)
    table.to_csv(CSV_FILE, index=False)

    # 2. How big is each file, in MB?
    parquet_mb = PARQUET_FILE.stat().st_size / 1000000
    csv_mb = CSV_FILE.stat().st_size / 1000000
    print("Parquet MB:", round(parquet_mb, 4))
    print("CSV MB:    ", round(csv_mb, 4))

    # 3. How long does it take to read only the score column?
    start = time.time()
    pd.read_parquet(PARQUET_FILE, columns=["score"])
    print("Parquet seconds:", round(time.time() - start, 4))

    start = time.time()
    pd.read_csv(CSV_FILE, usecols=["score"], dtype=str)
    print("CSV seconds:    ", round(time.time() - start, 4))


if __name__ == "__main__":
    main()