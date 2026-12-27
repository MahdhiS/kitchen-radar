"""Small tests for the complaints script."""
from datetime import date

import pandas as pd
import pytest

from extract_complaints import NEEDED_COLUMNS, check_columns, list_dates, save_table


def test_today_does_not_count(tmp_path):
    # 1. Save a tiny file from last Sunday and one from today, in an empty test folder
    folder = str(tmp_path)
    table = pd.DataFrame({"unique_key": ["1"]})
    save_table(table, folder, date(2027, 1, 3))
    save_table(table, folder, date(2027, 1, 10))

    # 2. Pretend that today is 10 January, and ask for the dates
    dates = list_dates(folder, date(2027, 1, 10))

    # 3. Only the file from before today may be in the list
    assert dates == [date(2027, 1, 3)]


def test_missing_column_stops_the_script():
    # 1. Make an empty table with all needed columns, then remove one
    table = pd.DataFrame(columns=NEEDED_COLUMNS)
    table = table.drop(columns="bbl")

    # 2. The check must stop the script
    with pytest.raises(SystemExit):
        check_columns(table)