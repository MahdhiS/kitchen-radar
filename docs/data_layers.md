# How we load, clean and test the data: bronze, silver and gold

The [extract step](data_extraction.md) saves the city's data as files in Azure. This page explains what happens next: how the files become tables, how we clean the tables, and how we know that the result is right.

It is the **L** and the **T** of our **ELT** pipeline: Extract, Load, Transform. A Python script does the load. SQL does the cleaning, and [dbt](https://docs.getdbt.com/docs/introduction) runs this SQL and tests the result. All the tables are in [Databricks](https://docs.databricks.com/aws/en/getting-started/free-edition), a platform for data work.

**What is ready (December 2026):** bronze and silver, for the restaurant inspections and for the 311 food complaints. Gold is planned.

**New here?** The [data profiling report](data_profiling.md) explains the city's words, such as score, initial inspection and `bbl`.

## 1. The picture

```mermaid
flowchart LR
    A[(Files in Azure<br/>every week)] --> B[Two load scripts:<br/>inspections and complaints]
    B --> C[(Bronze<br/>the data as it came)]
    C --> D[dbt: clean]
    D --> E[(Silver<br/>clean)]
    E --> F{dbt: 26 tests}
    F -->|pass or warn| G[(Gold, planned<br/>our own rules)]
    F -->|fail| H[Stop: gold keeps<br/>last week's data]
```

## 2. Three layers

Each layer has one job. This way of building is called the **medallion architecture**.

| Layer | What is in it | Databricks calls it | Ready? |
|---|---|---|---|
| **Bronze** | The city's data, as it came. We change no value | "raw, unvalidated data" | Yes |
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

*Other names: many dbt projects say **staging** for silver and **marts** for gold.*

## 3. Bronze: did everything arrive?

Each dataset has its own load script: [load_inspections.py](../scripts/load_inspections.py) and [load_complaints.py](../scripts/load_complaints.py). They run after the extract step, and both do the same five things:

1. They find the files that we need in Azure.
2. They count the rows in these files.
3. They copy the rows into a **volume**, a folder for files in Databricks.
4. They count the rows of the copy and compare the two numbers. This is called **data reconciliation**.
5. They replace the bronze table, **only if the two numbers are equal**.

![Load both tables: the scripts choose the files in Azure, copy them to Databricks, compare the row counts, and replace the bronze table. If the counts differ, the script stops and last week's table stays](images/load_bronze.png)

At the end of December 2026, the numbers were equal in all three places (the files, the copy and the table): 296,214 rows for the inspections, and 98,836 rows for the complaints.

**What if they are not equal?** Example: the file has 296,214 rows, but only 150,000 arrive. The script stops before step 5. Bronze still has last week's table, which is old but complete.

**What if the script runs twice?** The result is the same, because the table is replaced and no rows are added. This is called **idempotency**. The replace is also **atomic**: it happens completely or not at all. Databricks says that "there is never a time when the table doesn't exist" ([source](https://docs.databricks.com/aws/en/delta/drop-table)).

### Three choices in bronze

**Every column is text.** Imagine that the city sends the word `pending` as a score. A number column cannot hold this word, but a text column can. So the load never fails because of one strange value. Databricks recommends text for most bronze columns too, "to protect against unexpected schema changes" ([source](https://docs.databricks.com/aws/en/lakehouse/medallion)).

**One new column, `load_date`.** It is the date of the file, and not the date of the run. If we load an old file again, we still know how old its data is.

**Only the newest week of the inspections.** We first measured how much changes in a week. We compared our files of 23 and 28 December 2026:

| | Inspections |
|---|---|
| In both files, with a score | 82,524 |
| The score is different | 48 |
| The label is different (28 points or more) | 11 |

If we kept every week in bronze, we would add about 296,000 rows a week for about 50 changes. So bronze has only the newest week, and Azure keeps all the files. The changes are still important, because our model predicts the **first** score. A [dbt snapshot](https://docs.getdbt.com/docs/build/snapshots) will save them. It adds a row only when something changed (**SCD Type 2**). The snapshot is planned.

*Source: the output of [check_changed_scores.py](../scripts/check_changed_scores.py).*

### Why the complaints need more than one file

The inspections come as the whole table every week, so the newest file has everything. The complaints are different. We download the whole table only sometimes (a **full** file). In the other weeks, we download only the new and changed complaints (a **changes** file). The [extract page](data_extraction.md) explains why.

So one file is not enough. The script takes **the newest full file, and every changes file after it**:

| File | Rows |
|---|---|
| Full file of 27 December 2026 | 97,773 |
| Changes file of 28 December 2026 | 1,063 |
| **Together in bronze** | **98,836** |

Now a complaint can be in bronze two times: once in the full file, and once in the changes file. That is normal. Bronze shows what we received, and silver solves it (section 4).

## 4. Silver: how we clean

Each dataset has one SQL file with all its cleaning:

| File | One row is |
|---|---|
| [inspections.sql](../kitchen_radar_dbt/models/silver/inspections.sql) | One violation at one inspection |
| [complaints.sql](../kitchen_radar_dbt/models/silver/complaints.sql) | One complaint |

### What we clean in the inspections

| What we do | Problem in our [issue log](data_issues.md) | The SQL |
|---|---|---|
| Change text into numbers and dates | Every bronze column is text | [`try_cast`](https://docs.databricks.com/aws/en/sql/language-manual/functions/try_cast) |
| Change a value that only looks real to empty, for example `N/A` or the borough `0` | I-02, I-04, I-05, I-06, I-17 to I-20 | [`nullif`](https://docs.databricks.com/aws/en/sql/language-manual/functions/nullif) and `case when` |
| Change several spaces to one space | I-21 | `regexp_replace` |
| Keep one row of each exact copy | I-01 | `select distinct` |

### What we clean in the complaints

| What we do | Problem in our [issue log](data_issues.md) | The SQL |
|---|---|---|
| Keep only the newest version of each complaint | It comes from our own files, so it is not in the log | [`row_number`](https://docs.databricks.com/aws/en/sql/language-manual/functions/row_number) |
| Change text into numbers and dates | Every bronze column is text | `try_cast` |
| Change the text `N/A`, and a `bbl` with only zeros, to empty | C-02, C-11 | `nullif` |
| Change `:updated_at` from UTC to New York time | C-03 | [`from_utc_timestamp`](https://docs.databricks.com/aws/en/sql/language-manual/functions/from_utc_timestamp) |

### The complaints: keep only the newest version

This step is called **deduplication**. A made-up example, with one complaint in bronze:

| `unique_key` | `status` | `:updated_at` | `load_date` |
|---|---|---|---|
| 501 | In Progress | 20 December | 27 December |
| 501 | Closed | 27 December | 28 December |

These two rows are not two complaints. They are two **versions** of complaint 501. If we keep both, we count one complaint two times.

**How do we find the newest version?**

1. We make one group for each complaint (`partition by unique_key`).
2. In each group, we put the row with the newest `:updated_at` first. If two rows have the same time, the row from the newer file is first.
3. We number the rows in each group: 1, 2, 3 (`row_number`).
4. We keep only the rows with the number 1.

So silver has one row for complaint 501, and its status is Closed.

**Why do we not use `select distinct`, like in the inspections?** `distinct` removes a row only if it is the same as another row in **every** column. The copies in the inspections are like that. The two versions of complaint 501 have a different status, so `distinct` keeps both.

**What if three people complain about the same place?** Then we have three complaints with three different `unique_key` values, and we keep all of them. We remove old versions, never complaints.

### Our rules for cleaning

**We fix only the problems that we found.** Each fix has a proof in one of our notebooks ([inspections](../notebooks/01_profile_inspections.ipynb), [complaints](../notebooks/02_profile_311.ipynb)) and a row in the issue log. For all the other problems, we have tests (section 5). If we repaired everything without a message, we would not see that the city changed something.

**We empty a value, and we keep the row.** Example: Taco Shop has no complete `bbl`, but its scores and dates are fine. If we delete the row, Taco Shop can never be on our list. So we delete only the exact copies and the old versions.

**One strange value does not stop the cleaning.** If the score is `pending`, `try_cast` makes it empty. The normal `cast` would stop with an error. But then a value is lost, so a test counts these lost values.

### Columns that we leave out

| Column | Why |
|---|---|
| `location` (both datasets) | It repeats `latitude` and `longitude` |
| `:id` (inspections) | The city gives every row its own `:id`, even an exact copy. With this column, two copies are never equal, and `distinct` finds nothing |
| `:id` (complaints) | Our primary key is `unique_key` |

The complaints have many more columns that we do not need, for example about taxis, bridges and parks. The [data dictionary](data_dictionary_311.md#the-columns-we-do-not-need) lists them with the reasons.

### Did the cleaning do what we expected?

We compared bronze with silver. **The inspections**, for the file of 28 December 2026:

| | Bronze minus silver | Why |
|---|---|---|
| Rows | 225 | The exact copies: 296,214 rows became 295,989 |
| Filled `building` values | 398 | 64 with `N/A` and 334 with only zeros |
| Filled `bbl` values | 4,171 | 4,146 with one digit and 25 with only zeros after the borough |

*The numbers for `building` and `bbl` do not include the 225 copies.*

**The complaints**, for the files of 27 and 28 December 2026:

| | Bronze | Silver | Why |
|---|---|---|---|
| Rows | 98,836 | 97,801 | 1,035 old versions are gone |
| Different complaints | 97,801 | 97,801 | We lost no complaint |
| The text `N/A` | 18,689 | 0 | Changed to empty |
| A `bbl` with only zeros | 1 | 0 | Changed to empty |

Every difference has a reason. You can check the inspections with this query:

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
- Use only the complaints about the place `Restaurant/Bar/Deli/Bakery` (C-05).
- Join the complaints with the restaurants. A complaint without a `bbl` is left out there, because it cannot reach a restaurant (C-01).

## 5. Silver: are the values right?

A **data test** is a query that looks for bad rows. dbt says: "If the data test returns zero failing rows, it passes" ([source](https://docs.getdbt.com/docs/build/data-tests)). We have 26 tests: 17 for the inspections and 9 for the complaints. Ten are ready tests from dbt (**generic tests**) in [silver.yml](../kitchen_radar_dbt/models/silver/silver.yml). Sixteen are our own queries (**singular tests**) in [tests/silver](../kitchen_radar_dbt/tests/silver).

### Stop or warn?

Nobody watches the pipeline on Sunday night. So each test must know what to do when it finds something. We have one rule: **broken data stops, new things warn.**

- **Stop.** Example: 2,000 rows have no restaurant ID. We do not know who was inspected, so the list would be wrong.
- **Warn.** Example: the city adds a new grade, `D`. Nothing is broken, but we want to know about it.

dbt calls this setting [severity](https://docs.getdbt.com/reference/resource-configs/severity).

### Inspections: seven tests stop the pipeline

| Test | What could go wrong |
|---|---|
| `camis` is not empty | We do not know which restaurant it was |
| `inspection_date` is not empty | We do not know when it was |
| `camis_has_8_digits` | The restaurant ID is cut or wrong |
| `no_duplicate_violations` | The same violation is counted twice |
| `one_score_per_inspection` | Our key does not identify one inspection any more |
| `initial_inspections_exist` | The city renames the visit that we predict, and we get no new ones |
| `silver_is_not_too_small` | Our own SQL deletes too many rows |

### Inspections: two tests warn first, and stop when the number is high

| Test | Warns | Stops | Why this limit |
|---|---|---|---|
| `initial_inspections_have_a_score` | From 1 visit | Over 300 visits | The city does about 300 initial inspections in a week ([notebook 1](../notebooks/01_profile_inspections.ipynb), section 5.2). So a whole week has no score |
| `values_we_could_not_convert` | From 1 row | Over 1,000 rows | About one week of visits, counted in rows. This is our own estimate |

### Inspections: eight tests only warn

| Test | What it tells us |
|---|---|
| New values in `boro`, `grade`, `critical_flag` or `action` (four tests) | The city changed something |
| `bbl_fits_the_borough` | The `bbl` and the borough do not agree |
| `position_is_in_new_york` | The position on the map is far outside the city |
| `no_inspections_in_the_future` | A date is probably a typing mistake |
| `no_extra_spaces` | A text column has extra spaces |

### Complaints: nine tests

| Test | What could go wrong | Stop or warn? |
|---|---|---|
| `unique_key` is not empty, and it is there only once (two tests) | We count a complaint two times | Stop |
| `no_complaint_is_lost` | Our own SQL removes a complaint | Stop |
| `restaurant_complaints_exist` | The city changes the text `Restaurant/Bar/Deli/Bakery`, and gold finds no new complaints | Stop |
| `food_establishment_complaints_exist`, `food_poisoning_complaints_exist` (two tests) | The city renames one of our two types, and we do not get these complaints any more | Stop |
| `created_date` is not empty | We do not know when the complaint was made | Warn from 1, stop over 360 |
| `complaint_bbl_has_10_digits` | The city writes the `bbl` in another way, and no complaint finds its restaurant | Warn from 1, stop over 360 |
| New values in `status` | The city changed something | Warn |

**Why 360?** A normal week has about 360 new complaints ([notebook 2](../notebooks/02_profile_311.ipynb), section 6). So the limit means "as many as in a whole week".

**Why can one empty `inspection_date` stop the pipeline, but one empty `created_date` cannot?** The date is a part of the key of an inspection. Without it, we do not know which inspection the row belongs to. A complaint has its own key, `unique_key`. Without its date, we cannot use this one complaint, but all the others are fine.

**Why does even 1 lost complaint stop the pipeline?** An empty date can come from the city. A lost complaint can only come from a mistake in our SQL, because nothing in our SQL should remove a whole complaint. Bronze has more **rows** than silver, but both must have the same **complaints**.

**Which tests did we not write?** We ask two questions: is the damage big, and would nobody notice it? If both answers are yes, we write a test. For example, a new text in `descriptor` does no damage, so it has no test.

### Three inspections tests that need an explanation

**`camis` has two tests. Is one not enough?** No. The second test looks for IDs where the length is not 8. If the ID is empty, its length is unknown. SQL cannot say that "unknown" is different from 8, so the test does not find the empty ID. This is called **three-valued logic**: true, false and unknown ([source](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-null-semantics)). Only the test for empty values finds this row.

**Why `initial_inspections_exist` looks at the last 30 days.** Example: in March, the city renames `Cycle Inspection / Initial Inspection`. The old visits keep the old name. So a test on the whole table finds the old name for years and sees no problem. A test on the last 30 days finds nothing, and it stops. Can this be bad luck? No. A normal week has about 300 of these visits, and even the lowest week of three years had 34 ([notebook 1](../notebooks/01_profile_inspections.ipynb), section 5.2).

**Why `silver_is_not_too_small` compares two tables.** Example: a teammate sees many empty grades and adds `where grade is not null`. It looks tidy. But a bad initial inspection has no grade yet ([data dictionary](data_dictionary_inspections.md), section 5). So this line deletes the inspections that we want to predict. The other tests look only at the rows that are left, and these rows are fine. This test compares silver with bronze, and stops if more than 5% of the rows are gone. Normally, we remove about 0.1%. The 5% is our own estimate.

### Inspections: columns without a test for new values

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
| Bronze | The new data, as it came |
| Silver | The new data, **with the problem**. dbt builds the table first and tests it after that |
| Gold (planned) | Last week's data. It is old, but it passed all the tests |

The weekly list will come from gold. So the inspectors get last week's list, and not a wrong list.

**One weak point:** silver already has the bad data when the test finds it. There is a stronger way: write the new data into a second table, test it, and replace the real table only if it is good. This is called [write-audit-publish](https://www.getdbt.com/blog/testing-is-not-enough-transforming-data-quality-with-write-audit-publish). We do not need it for silver, because the list will read only gold.

### Which check protects which step?

| Step | The question | The check | If it fails |
|---|---|---|---|
| City to Azure | Is the download complete? | The [extract script](data_extraction.md#3-how-do-we-know-that-nothing-is-missing) compares our rows with the city's | Nothing is saved |
| Azure to bronze | Did everything arrive? | The load scripts compare the files with the copy | Bronze keeps last week's table |
| Bronze to silver | Are the values right? | 26 dbt tests | Everything after silver is skipped |

## 7. Two places to work: dev and prod

A mistake in our SQL must not change the real list. So we have two places with the same table names:

| | Dev (development) | Prod (production) |
|---|---|---|
| **Used for** | Trying a change | The real tables |
| **Catalog in Databricks** | `kitchen_radar_dev` | `kitchen_radar` |
| **Can it break?** | Yes | No, we change it only after dev is green |

A **catalog** is the top folder for tables in Databricks. Only this name is different, so the same SQL works in both places. If we forget to name a place, dbt uses dev.

**Bronze exists only once.** Dev and prod read the same bronze tables, because a second copy would hold the same data. dbt also recommends that all environments "begin with the same input data" ([source](https://docs.getdbt.com/best-practices/dbt-unity-catalog-best-practices)). The price is that a bad load reaches both places. So each load script checks the copy before it replaces the table.

## 8. What we did not choose

| Option | Why not |
|---|---|
| **Keep everything only in Databricks** | We use the Free Edition, and it has no service guarantee ([source](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)). It must not have the only copy of files that we cannot download again. If we lose Databricks, we build all the tables again from Azure |
| **Keep every week of the inspections in bronze** | It adds about 296,000 rows a week for about 50 changes (section 3) |
| **Put the load at the end of the extract script** | If Databricks is down after a good download, we want to repeat only the load. We do not want to ask the city again |
| **Stop for every problem** | Three strange rows would keep back the whole list |
| **Warn for every problem** | A wrong list could reach the inspectors |

## 9. How to run it

Follow the setup in the [README](../README.md#how-to-run-it) first. Then run the two loads from the main folder:

```bash
uv run python scripts/load_inspections.py
uv run python scripts/load_complaints.py
```

The dbt commands run inside the dbt folder. The first one builds and tests in dev, and the second one does the same in prod:

```bash
cd kitchen_radar_dbt
uv run dbt build
uv run dbt build --target prod
```

On 31 December 2026, both ended with `PASS=28`: two tables and 26 tests.

**Today, we start these commands by hand.** Later, Apache Airflow will start them every Sunday night.
