# How we get the data: the extract step

KitchenRadar uses two public tables from New York City: the restaurant inspections and the 311 food complaints. This page explains how we download them, how we check that nothing is missing, and where we save them.

It is the **E** of our **ELT** pipeline: Extract, Load, Transform. In this step, we save the data **exactly as the city gives it**. We do not clean anything here. All the cleaning comes later, in SQL ([how we load, clean and test the data](data_layers.md)). If a cleaning rule is wrong, we change the SQL and run it again, because the original data is still there.

**New here?** The [data profiling report](data_profiling.md) explains the city's words, such as score, initial inspection and re-inspection.

## 1. The picture

```mermaid
flowchart LR
    A[Inspections API] --> B[extract_inspections.py]
    C[311 API] --> D[extract_complaints.py]
    B --> E[(Raw files in Azure<br/>Parquet)]
    D --> E
```

Two Python scripts ask the city for the data, page by page. Each script checks the download and saves it as one Parquet file. The files are in Azure Data Lake Storage, in a container called `raw`:

```
raw/
├── inspections/
│   ├── date=2026-12-26/inspections.parquet
│   └── date=2026-12-28/inspections.parquet
└── complaints/
    ├── full/date=2026-12-27/complaints.parquet
    └── changes/date=2026-12-28/complaints.parquet
```

Every download has its own folder with the date.

## 2. Two tables, two ways to download

| | Inspections | 311 food complaints |
|---|---|---|
| **Method** | **Full snapshot:** the whole table, every week | **Incremental load:** only the new and changed rows, every week |
| **Why** | The city rewrites the whole table, so every row looks new | The city changes only a small part of the rows, and the column `:updated_at` shows which ones |
| **Size** | 296,214 rows on 28 December 2026 | 97,773 rows in the first full download, then 1,063 rows in the first weekly download |
| **Script** | [extract_inspections.py](../scripts/extract_inspections.py) | [extract_complaints.py](../scripts/extract_complaints.py) |

*Sources: how the city updates the tables is in the [inspections data dictionary](data_dictionary_inspections.md) and the [311 data dictionary](data_dictionary_311.md). The sizes are the output of our scripts, 26 to 28 December 2026.*

**Why do we keep every snapshot of the inspections?** The city shows only the table of today. Example: Taco Shop has a score of 30 on Sunday. After a hearing, the city changes it to 25. Next Sunday, the city's table shows only 25, but our old file still shows 30.

### How the full snapshot works

![Extract the inspections: source row count, offset pagination, data reconciliation, data validation, and save. If the counts differ, the script downloads again. If a check fails, it stops and saves nothing](images/extract_inspections.png)

1. **Source row count.** The script asks the city how many rows the table has.
2. **Offset pagination.** It downloads 50,000 rows at a time. `$limit` says how many rows we take, and `$offset` says how many rows we skip. An empty page means that we have everything.
3. **Data reconciliation.** It asks the city for the count again. The city's count before, our number of different rows and the city's count after must be the same. If not, it downloads everything again.
4. **Data validation.** It checks that the table has at least 250,000 rows (**volume check**) and all the columns that we need (**schema check**).
5. **Save.** It saves one Parquet file in the folder of the date.

**Example from 28 December 2026.** The city had 296,214 rows. The script downloaded 5 pages with 50,000 rows and a last page with 46,214 rows. The next page was empty, so it stopped. All three counts were 296,214.

### How the incremental load works

![Extract the complaints: the watermark is 26 December and the lookback window is 3 days, so the script downloads all changes since 23 December. Then it saves them and compares the totals. If the totals differ, it does a full refresh](images/extract_complaints.png)

First, the script looks at our last full file. If there is none, or if it is 28 days old or older, it downloads all the complaints. This is a **full refresh**. In all the other weeks, it downloads only the changes:

1. The script reads our own files and finds the newest `:updated_at`. This is the **watermark**: it shows how far we have the data.
2. It goes back 3 more days, because a row can arrive late. This is the **lookback window**.
3. It downloads every complaint that was updated since then, with the same pages and the same count check as the inspections.
4. It saves the changes, and then it compares our total with the city's total. If they differ, it does a full refresh.

**Example from 28 December 2026.** The watermark was 26 December, so the script asked for everything updated since 23 December. It got 1,063 rows. Only 28 of them were new complaints. We already had the other 1,035: the city updated them again, or they were inside the 3 days.

So the same complaint can be in more than one file. The [cleaning step](data_layers.md#the-complaints-keep-only-the-newest-version) keeps only the newest version. This is called **deduplication**.

**Why 3 days?** We compared an old file with a newer full download. 96,775 complaints had to be in the old file, and all of them were there: 0 rows were late. This is only one test, so we keep 3 days and test again.

*Source: the output of [check_late_rows.py](../scripts/check_late_rows.py), 27 December 2026.*

## 3. How do we know that nothing is missing?

| What could go wrong? | How we notice it | What the script does |
|---|---|---|
| A page is lost, or the table changes during the download (a **race condition**) | We ask the city for its number of rows before and after. Both numbers must be the same as our number of **different** rows | Downloads again, at most 3 times. Then it stops |
| The city's own table is broken and much too small | We expect at least 250,000 inspections and 90,000 complaints. We chose these limits ourselves | Stops |
| A column that we need is gone | The script has a list of the needed columns | Stops |
| The city deleted a complaint | After every weekly download, we compare our total with the city's total | Downloads all complaints again (a **full refresh**) |

Comparing our numbers with the numbers of the source is called **data reconciliation**. On 28 December 2026, we had 97,801 different complaints, and the city had 97,801 too.

Equal totals are not a full proof. If the city deleted one complaint and we missed another one, both totals are equal, and we see nothing. So we also do a full refresh **every 28 days**.

**A script saves only after all its checks passed.** A bad download never replaces a good file.

### A known weakness of the incremental load: deleted rows

A changes file shows only the rows that exist and were updated. It cannot tell us that a row is gone. Every incremental load with a watermark has this weakness. Microsoft says the same about its own tool: "Watermark-based incremental copy can't detect rows that are deleted from the source."

![Made-up example in four steps: the city deletes complaint 502, our table still has it and the totals differ, after the full refresh our table is correct again, and the planned snapshot will show that 502 was deleted](images/deleted_complaint.png)

A made-up example: we have the complaints 501, 502 and 503, and then the city deletes 502.

1. **After the weekly changes:** we have 3 complaints, and the city has 2. The totals differ, so we know that something is wrong. We do not know which complaint it is.
2. **After the full refresh:** the new full file has only 501 and 503, and our table is built again from this file. So our table is correct, but it does not say that 502 was deleted.

**Our decision:** the totals and the full refresh keep our table correct. To know **which** complaint was deleted, we need to compare the new data with the older data. A [dbt snapshot](https://docs.getdbt.com/docs/build/snapshots) will do this. It is planned.

*Source: [Microsoft, incremental copy in Copy job](https://learn.microsoft.com/en-us/fabric/data-factory/incremental-copy-job).*

### Why the pages need an order

We download 50,000 rows at a time. Without a fixed order, the city can give the rows in a different order for each page. Then one row can come twice, and another row can be missing. So we sort by `:id`, a different value in each row. The city's documentation asks for this too: "make sure you provide an $order clause or at a minimum $order=:id".

*Source: [Socrata, Paging Through Data](https://dev.socrata.com/docs/paging.html)*

## 4. What happens when something fails?

- **The problem can go away by itself**, for example no answer or a busy server. The script waits 5, 10 and then 20 seconds, and tries the same page again. This is called **exponential backoff**. After 4 tries, it stops.
- **The problem will not go away**, for example a wrong address. The script stops at once.

In both cases, the files that we already have stay as they are.

**What if we miss one Sunday?** For the complaints, we lose nothing. The watermark is older, so the next run asks for two weeks. For the inspections, the snapshot of that Sunday is lost, because the city shows only the table of today.

## 5. Running a script twice is safe

Sometimes a script runs twice on the same day, for example after a problem with the internet. The second run must not add the same data again, and it must not lose anything. This is called **idempotency**.

- **The file name depends only on the date.** So the second run replaces the file of the first run, and there is still only one file.
- **The files of today do not count when the script looks for the watermark.** So both runs start from the same point and download the same period.

The second rule is important. Without it, the second run would start from the file of the first run. It would download fewer rows and replace the good file with a smaller one, without an error.

**We tested it.** On 28 December 2026, we ran both scripts twice in Azure. There was still one file for each table and date. A [unit test](../tests/test_extract_complaints.py) checks the second rule.

## 6. Where we save the files

| Choice | What we use | Why |
|---|---|---|
| **File format** | Parquet | It stores the table column by column. Our inspections file has 17.0 MB as Parquet and 169.9 MB as CSV |
| **Place** | Azure Data Lake Storage, region Japan East | Storage in the cloud, so the files do not depend on one laptop. Two scripts copy the files from here [into Databricks](data_layers.md) |
| **Copies** | Zone-redundant storage (ZRS): the data is copied to at least three zones, and each zone is a separate location | We cannot download an old inspections snapshot again |
| **Access** | We sign in with our own account. There is no key or password in the code. The account may read and write only where its role allows it | A key in a file can be stolen or shared by accident |

One line in the `.env` file decides where the files go. Without this line, the scripts save on the laptop, in `data/raw/`. So we can test a change on the laptop first. The code is the same for both places.

*Sources: file sizes from [compare_formats.py](../scripts/compare_formats.py). ZRS: [Microsoft, Azure Storage redundancy](https://learn.microsoft.com/en-us/azure/storage/common/storage-redundancy). Sign-in: [Microsoft, Authorize access with Microsoft Entra ID](https://learn.microsoft.com/azure/storage/common/storage-auth-aad).*

## 7. What we did not choose

| Option | Why not |
|---|---|
| **ETL:** clean first, save after that | It would also work for our size. But our cleaning rules will change. With ELT, we only run the SQL again |
| **A full download of the complaints every week** | It would also work, because the table is small. The incremental load downloads much less, and it still works when a table grows |
| **An incremental load for the inspections** | The city rewrites all the rows, so it would download everything each time |
| **Daily downloads** | The list for the inspectors is made once a week, so weekly data is enough |

## 8. How to run it

Follow the setup in the [README](../README.md) first. Then:

```bash
uv run python scripts/extract_inspections.py
uv run python scripts/extract_complaints.py
```

Do not run them shortly after 23:00 UTC. The city rewrote the inspections table at this time on all four days that we checked.

**Today, we start the scripts by hand.** Later, Apache Airflow will start them every Sunday night.
