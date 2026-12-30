# How we load, clean and test the data: bronze, silver and gold

The [extract step](data_extraction.md) saves the city's data as files in Azure. This page explains what happens next: how the files become tables, how we clean the tables, and how we know that the result is right.

It is the **L** and the **T** of our **ELT** pipeline: Extract, Load, Transform. A Python script does the load. SQL does the cleaning, and [dbt](https://docs.getdbt.com/docs/introduction) runs this SQL and tests the result. All the tables are in [Databricks](https://docs.databricks.com/aws/en/getting-started/free-edition), a platform for data work.

**What is ready (December 2026):** bronze and silver for the restaurant inspections. The 311 complaints are next. Gold is planned.

**New here?** The [data profiling report](data_profiling.md) explains the city's words, such as score, initial inspection and `bbl`.

## 1. The picture

```mermaid
flowchart LR
    A[(Files in Azure<br/>every week)] --> B[load_inspections.py]
    B --> C[(Bronze<br/>newest week, as it came)]
    C --> D[dbt: clean]
    D --> E[(Silver<br/>clean)]
    E --> F{dbt: 17 tests}
    F -->|pass or warn| G[(Gold, planned<br/>our own rules)]
    F -->|fail| H[Stop: gold keeps<br/>last week's data]
```

## 2. Three layers

Each layer has one job. This way of building is called the **medallion architecture**.

| Layer | What is in it | Databricks calls it | Ready? |
|---|---|---|---|
| **Bronze** | The city's newest file, as it came. We change no value | "raw, unvalidated data" | Yes |
| **Silver** | The same data, but clean | "validated, cleaned, and enriched versions of the data" | Yes |
| **Gold** | Our own rules, for example "28 points or more is a bad inspection" | "highly refined views of the data" | Planned |

*Source: [Databricks, medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion).*

A made-up example, with one violation of Taco Shop:

| Column | Bronze | Silver | What happened |
|---|---|---|---|
| `street` | `EAST   14 STREET` | `EAST 14 STREET` | Several spaces became one |
| `building` | `N/A` | *(empty)* | The text `N/A` means "missing" |
| `score` | `30` (text) | `30` (number) | Now we can calculate with it |

**How do we choose between silver and gold?** We ask one question: would every project with this data want this change?

- **Yes:** it belongs in silver. Example: the text `N/A` is a missing value for everybody.
- **No:** it belongs in gold. Example: "28 points or more is bad" is only our rule.

This question is our own way to decide. It is not an official rule.

*Other names: many dbt projects say **staging** for silver and **marts** for gold. Our notebooks also say "staging layer". It is the same layer as silver.*

## 3. Bronze: did everything arrive?

[load_inspections.py](../scripts/load_inspections.py) runs after the extract step:

1. It finds the newest file in Azure.
2. It counts the rows in this file.
3. It copies the file into Databricks.
4. It counts the rows of the copy and compares the two numbers. This is called **data reconciliation**.
5. It replaces the bronze table, **only if the two numbers are equal**.

On 30 December 2026, all three places had 296,214 rows: the file, the copy and the table.

**What if they are not equal?** Example: the file has 296,214 rows, but only 150,000 arrive. The script stops before step 5. Bronze still has last week's table, which is old but complete.

**What if the script runs twice?** The result is the same, because the table is replaced and no rows are added. This is called **idempotency**. The replace is also **atomic**: it happens completely or not at all. Databricks says that "there is never a time when the table doesn't exist" ([source](https://docs.databricks.com/aws/en/delta/drop-table)).

### Three choices in bronze

**Every column is text.** Imagine that the city sends the word `pending` as a score. A number column cannot hold this word, but a text column can. So the load never fails because of one strange value. Databricks recommends text for most bronze columns too, "to protect against unexpected schema changes" ([source](https://docs.databricks.com/aws/en/lakehouse/medallion)).

**One new column, `load_date`.** It is the date of the file, and not the date of the run. If we load an old file again, we still know how old its data is.

**Only the newest week.** We first measured how much changes in a week. We compared our files of 23 and 28 December 2026:

| | Inspections |
|---|---|
| In both files, with a score | 82,524 |
| The score is different | 48 |
| The label is different (28 points or more) | 11 |

If we kept every week in bronze, we would add about 296,000 rows a week for about 50 changes. So bronze has only the newest week, and Azure keeps all the files. The changes are still important, because our model predicts the **first** score. A [dbt snapshot](https://docs.getdbt.com/docs/build/snapshots) will save them. It adds a row only when something changed (**SCD Type 2**). The snapshot is planned.

*Source: the output of [check_changed_scores.py](../scripts/check_changed_scores.py).*

## 4. Silver: how we clean

All the cleaning is in one file, [inspections.sql](../kitchen_radar_dbt/models/silver/inspections.sql). One row is still **one violation at one inspection**.

| What we do | Problem in our [issue log](data_issues.md) | The SQL |
|---|---|---|
| Change text into numbers and dates | Every bronze column is text | [`try_cast`](https://docs.databricks.com/aws/en/sql/language-manual/functions/try_cast) |
| Change a value that only looks real to empty, for example `N/A` or the borough `0` | I-02, I-04, I-05, I-06, I-17 to I-20 | [`nullif`](https://docs.databricks.com/aws/en/sql/language-manual/functions/nullif) and `case when` |
| Change several spaces to one space | I-21 | `regexp_replace` |
| Keep one row of each exact copy | I-01 | `select distinct` |

### Our rules for cleaning

**We fix only the problems that we found.** Each fix has a proof in [notebook 1](../notebooks/01_profile_inspections.ipynb) and a row in the issue log. For all the other problems, we have tests (section 5). If we repaired everything without a message, we would not see that the city changed something.

**We empty a value, and we keep the row.** Example: Taco Shop has no complete `bbl`, but its scores and dates are fine. If we delete the row, Taco Shop can never be on our list. So we delete only the exact copies.

**One strange value does not stop the cleaning.** If the score is `pending`, `try_cast` makes it empty. The normal `cast` would stop with an error. But then a value is lost, so a test counts these lost values.

### Two columns that we leave out

| Column | Why |
|---|---|
| `location` | It repeats `latitude` and `longitude` |
| `:id` | The city gives every row its own `:id`, even an exact copy. With this column, two copies are never equal, and `distinct` finds nothing |

### Did the cleaning do what we expected?

We compared bronze with silver, for the file of 28 December 2026:

| | Bronze minus silver | Why |
|---|---|---|
| Rows | 225 | The exact copies: 296,214 rows became 295,989 |
| Filled `building` values | 398 | 64 with `N/A` and 334 with only zeros |
| Filled `bbl` values | 4,171 | 4,146 with one digit and 25 with only zeros after the borough |

*The numbers for `building` and `bbl` do not include the 225 copies.*

Every difference has a reason. You can check it with this query:

```sql
select 'bronze' as layer,
    count(*) as all_rows,
    count_if(building is null) as empty_building,
    count_if(bbl is null) as empty_bbl
from kitchen_radar.bronze.inspections

union all

select 'silver',
    count(*),
    count_if(building is null),
    count_if(bbl is null)
from kitchen_radar.silver.inspections
```

### What silver does not do

These changes are our own rules, so they belong in gold:

- Leave out the restaurants that are not inspected yet (I-07).
- Leave out the 56 inspections with a score that is too low (I-08).
- Start in January 2024 (I-09).
- Mark an inspection with 28 points or more as bad.

## 5. Silver: are the values right?

A **data test** is a query that looks for bad rows. dbt says: "If the data test returns zero failing rows, it passes" ([source](https://docs.getdbt.com/docs/build/data-tests)). We have 17 tests. Six are ready tests from dbt (**generic tests**) in [silver.yml](../kitchen_radar_dbt/models/silver/silver.yml). Eleven are our own queries (**singular tests**) in [tests/silver](../kitchen_radar_dbt/tests/silver).

### Stop or warn?

Nobody watches the pipeline on Sunday night. So each test must know what to do when it finds something. We have one rule: **broken data stops, new things warn.**

- **Stop.** Example: 2,000 rows have no restaurant ID. We do not know who was inspected, so the list would be wrong.
- **Warn.** Example: the city adds a new grade, `D`. Nothing is broken, but we want to know about it.

dbt calls this setting [severity](https://docs.getdbt.com/reference/resource-configs/severity).

### Seven tests stop the pipeline

| Test | What could go wrong |
|---|---|
| `camis` is not empty | We do not know which restaurant it was |
| `inspection_date` is not empty | We do not know when it was |
| `camis_has_8_digits` | The restaurant ID is cut or wrong |
| `no_duplicate_violations` | The same violation is counted twice |
| `one_score_per_inspection` | Our key does not identify one inspection any more |
| `initial_inspections_exist` | The city renames the visit that we predict, and we get no new ones |
| `silver_is_not_too_small` | Our own SQL deletes too many rows |

### Two tests warn first, and stop when the number is high

| Test | Warns | Stops | Why this limit |
|---|---|---|---|
| `initial_inspections_have_a_score` | From 1 visit | Over 300 visits | The city does about 300 initial inspections in a week ([notebook 1](../notebooks/01_profile_inspections.ipynb), section 5.2). So a whole week has no score |
| `values_we_could_not_convert` | From 1 row | Over 1,000 rows | About one week of visits, counted in rows. This is our own estimate |

### Eight tests only warn

| Test | What it tells us |
|---|---|
| New values in `boro`, `grade`, `critical_flag` or `action` (four tests) | The city changed something |
| `bbl_fits_the_borough` | The `bbl` and the borough do not agree |
| `position_is_in_new_york` | The position on the map is far outside the city |
| `no_inspections_in_the_future` | A date is probably a typing mistake |
| `no_extra_spaces` | A text column has extra spaces |

### Three tests that need an explanation

**`camis` has two tests. Is one not enough?** No. The second test looks for IDs where the length is not 8. If the ID is empty, its length is unknown. SQL cannot say that "unknown" is different from 8, so the test does not find the empty ID. This is called **three-valued logic**: true, false and unknown ([source](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-null-semantics)). Only the test for empty values finds this row.

**Why `initial_inspections_exist` looks at the last 30 days.** Example: in March, the city renames `Cycle Inspection / Initial Inspection`. The old visits keep the old name. So a test on the whole table finds the old name for years and sees no problem. A test on the last 30 days finds nothing, and it stops. Can this be bad luck? No. A normal week has about 300 of these visits, and even the lowest week of three years had 34 ([notebook 1](../notebooks/01_profile_inspections.ipynb), section 5.2).

**Why `silver_is_not_too_small` compares two tables.** Example: a teammate sees many empty grades and adds `where grade is not null`. It looks tidy. But a bad initial inspection has no grade yet ([data dictionary](data_dictionary_inspections.md), section 5). So this line deletes the inspections that we want to predict. The other tests look only at the rows that are left, and these rows are fine. This test compares silver with bronze, and stops if more than 5% of the rows are gone. Normally, we remove about 0.1%. The 5% is our own estimate.

### Columns without a test for new values

A test that warns every week is useless, because after some time nobody reads it. This is called **alert fatigue** ([dbt, Test smarter, not harder](https://docs.getdbt.com/blog/test-smarter-not-harder)). So we test for new values only in columns with a short list that almost never changes.

| Column | Why there is no test for new values |
|---|---|
| `inspection_type` | It has 36 different values, and a new one is normal. `initial_inspections_exist` protects the one that we predict |
| `cuisine_description` | It has 90 different values, and a new type of food is normal |
| `violation_code`, `violation_description` | The city can change its rules |
| `dba`, `building`, `street` | Every new restaurant brings new values |

**Bronze has no dbt tests.** Bronze is an exact copy of the city's data, with all its mistakes. A test for `N/A` would fail every week. So in bronze we ask "did everything arrive?", and in silver we ask "are the values right?".

## 6. What happens when a test fails?

`dbt build` works in this order: build a table, test it, and only then build the next table. dbt says: "a test failure will cause those downstream resources to skip entirely" ([source](https://docs.getdbt.com/reference/commands/build)). **Downstream** means the tables that come after it.

So when a test stops the pipeline on Sunday night:

| Layer | What is in it on Monday |
|---|---|
| Bronze | The new file |
| Silver | The new data, **with the problem**. dbt builds the table first and tests it after that |
| Gold (planned) | Last week's data. It is old, but it passed all the tests |

The weekly list will come from gold. So the inspectors get last week's list, and not a wrong list. The [runbook](runbook.md) explains how we repair the problem.

**One weak point:** silver already has the bad data when the test finds it. There is a stronger way: write the new data into a second table, test it, and replace the real table only if it is good. This is called [write-audit-publish](https://www.getdbt.com/blog/testing-is-not-enough-transforming-data-quality-with-write-audit-publish). We do not need it for silver, because the list will read only gold.

### Which check protects which step?

| Step | The question | The check | If it fails |
|---|---|---|---|
| City to Azure | Is the download complete? | The [extract script](data_extraction.md#3-how-do-we-know-that-nothing-is-missing) compares our rows with the city's | Nothing is saved |
| Azure to bronze | Did everything arrive? | The load script compares the file with the copy | Bronze keeps last week's table |
| Bronze to silver | Are the values right? | 17 dbt tests | Everything after silver is skipped |

## 7. Two places to work: dev and prod

A mistake in our SQL must not change the real list. So we have two places with the same table names:

| | Dev (development) | Prod (production) |
|---|---|---|
| **Used for** | Trying a change | The real tables |
| **Catalog in Databricks** | `kitchen_radar_dev` | `kitchen_radar` |
| **Can it break?** | Yes | No, we change it only after dev is green |

A **catalog** is the top folder for tables in Databricks. Only this name is different, so the same SQL works in both places. If we forget to name a place, dbt uses dev.

**Bronze exists only once.** Dev and prod read the same bronze table, because a second copy would hold the same file. dbt also recommends that all environments "begin with the same input data" ([source](https://docs.getdbt.com/best-practices/dbt-unity-catalog-best-practices)). The price is that a bad load reaches both places. So the load script checks the copy before it replaces the table.

## 8. What we did not choose

| Option | Why not |
|---|---|
| **Keep everything only in Databricks** | We use the Free Edition, and it has no service guarantee ([source](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)). It must not have the only copy of files that we cannot download again. If we lose Databricks, we build all the tables again from Azure |
| **Keep every week in bronze** | It adds about 296,000 rows a week for about 50 changes (section 3) |
| **Put the load at the end of the extract script** | If Databricks is down after a good download, we want to repeat only the load. We do not want to ask the city again |
| **Stop for every problem** | Three strange rows would keep back the whole list |
| **Warn for every problem** | A wrong list could reach the inspectors |

## 9. How to run it

Follow the setup in the [README](../README.md#how-to-run-it) first. Then run the load from the main folder:

```bash
uv run python scripts/load_inspections.py
```

The dbt commands run inside the dbt folder. The first one builds and tests in dev, and the second one does the same in prod:

```bash
cd kitchen_radar_dbt
uv run dbt build
uv run dbt build --target prod
```

On 30 December 2026, both ended with `PASS=18`: one table and 17 tests.

**Today, we start these commands by hand.** Later, Apache Airflow will start them every Sunday night.
