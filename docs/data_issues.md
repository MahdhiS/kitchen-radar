# Data quality issue log

KitchenRadar uses two public sources from New York City: the **restaurant inspections** and the **311 food complaints**. This page lists every problem that we found in this data, and what we do about it. A list like this is called a [data quality issue log](https://www.lightsondata.com/the-ultimate-guide-to-a-data-quality-issues-log/). It grows during the project: when we find a new problem, we add a row.

**New here?** Read the [data profiling report](data_profiling.md) first. It has the most important results, and it explains [the city's words](data_profiling.md#the-citys-words), such as score, violation, initial inspection and `bbl`.

## How to read the tables

- **ID:** `I` is a problem in the restaurant inspections, and `C` is a problem in the 311 complaints. We use the ID in the code and in the commit messages.
- **Problem:** the name of the problem, and what it looks like in our data.
- **Dimension:** the part of data quality that the problem belongs to. The next table explains them. `-` means that no dimension fits: the values are not wrong, but we must know about it when we build the pipeline.
- **Fixed in:** the part of the pipeline that handles the problem. **Extract** downloads the data, **silver** cleans it, and **gold** adds our own rules. [How we load, clean and test the data](data_layers.md) explains these layers. The raw data never changes.
- **Found in:** the notebook and the section with the proof. **N1** is [notebook 1, inspections](../notebooks/01_profile_inspections.ipynb), and **N2** is [notebook 2, complaints](../notebooks/02_profile_311.ipynb).
- **Status:**
  - **Open:** we decided what to do, but the code is not written yet.
  - **Fixed:** the code is written and tested.
  - **Recorded:** we know the problem, and it needs no fix.

All the numbers are from December 2026.

### The six data quality dimensions

| Dimension | The question it asks |
|---|---|
| Accuracy | Is the value true in the real world? |
| Completeness | Do we have all the data that we need? |
| Uniqueness | Is every record in the table only once? |
| Consistency | Do the values agree with each other? |
| Timeliness | Is the data there when we need it? |
| Validity | Does the value have the right format, type and range? |

*Source: [Meet the data quality dimensions](https://www.gov.uk/government/news/meet-the-data-quality-dimensions), UK Government Data Quality Hub. The questions are in our own words, and we chose the dimension of each problem.*

We have no problem under accuracy or timeliness yet. To test accuracy, we would have to compare the data with the real restaurants, and we cannot do that.

### Two names that we use often

- **Sentinel value:** a value that looks real but means "missing", for example the borough `0` ([source](https://www.oreilly.com/content/handling-missing-data/)).
- **Orphaned record:** a row that has no partner in the other table ([source](https://ibm.com/think/topics/data-profiling)).

## Restaurant inspections

**Inspected restaurants:** in some rows, we counted only the restaurants that have at least one real inspection. The table also has 4,153 restaurants that are not inspected yet (I-07). Our pipeline cleans all of them, so it changes more rows than the number in this table.

| ID | Problem | Dimension | How many | What we do | Fixed in | Found in | Status |
|---|---|---|---|---|---|---|---|
| I-01 | **Exact duplicates:** two rows are the same in every column | Uniqueness | 225 of 296,005 rows | Keep one of each | Silver | N1, 3.3 | Fixed |
| I-02 | **Invalid format:** `bbl` has only the borough code (1 digit, but it should have 10) | Validity | 4,146 rows, 604 restaurants | Change it to empty. Keep the restaurant | Silver | N1, 3.4 | Fixed |
| I-03 | **Missing values:** some location columns are empty | Completeness | For example, `bbl` in 1,480 rows and `zipcode` in 2,935 rows, only inspected restaurants | Keep them empty. Keep the restaurant | None | N1, 4.1 | Recorded |
| I-04 | **Sentinel value:** the borough is `0` | Completeness | 194 rows, 21 inspected restaurants | Change it to empty. Keep the restaurant | Silver | N1, 4.3 | Fixed |
| I-05 | **Sentinel value:** the latitude and longitude are `0` | Completeness | 354 inspected restaurants | Change them to empty | Silver | N1, 4.5 | Fixed |
| I-06 | **Sentinel value:** a missing value is written as the text `N/A` | Completeness | `dba` (the restaurant name) 2 rows, `building` 64, `street` 61 | Change it to empty | Silver | N1, 4.4 | Fixed |
| I-07 | **Sentinel value:** the date `1900-01-01` means "not inspected yet" | Completeness | 4,153 rows, 4,153 restaurants | Do not count these rows as inspections. Keep them in the raw data, because they show new restaurants | Gold | N1, 3.2 | Open |
| I-08 | **Conflicting values:** the score is too low. A critical violation (a serious problem) gives at least 5 points, but the score is below 5 ([source](https://www.nyc.gov/assets/doh/downloads/pdf/rii/how-we-score-grade.pdf)) | Consistency | 56 of 46,791 initial inspections | Do not use them for the label (the value that the model predicts) | Gold | N1, 4.8 | Open |
| I-09 | **Survivorship bias:** the city removes closed restaurants and keeps about three years for each restaurant, so the older years are not complete | Completeness | 833 initial inspections in 2022, and 12,377 in 2024 | Start the model data in January 2024. Save our own snapshots | Gold and extract | N1, 5.2 and N2, 6 | Open |
| I-10 | **Full replace:** the city rewrites the whole table, so `:updated_at` does not show which rows changed | - | All 295,976 rows on 22 December 2026 | Save a full snapshot every week and compare it with the one before | Extract | N1, 6 | Open |
| I-11 | **Overwritten values:** the owner can ask for a hearing, and the score can change after it (**adjudication**). Then the old score is lost ([source](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx)) | Completeness | 48 of 82,524 inspections had a different score after 5 days (23 to 28 December). For 11 of them, the label changed too ([script](../scripts/check_changed_scores.py)) | Keep every version of a score (**SCD Type 2**), and use the first one that we see for the label | Gold | [Dictionary](data_dictionary_inspections.md), 6 | Open |
| I-12 | **Conflicting values:** the grade does not match the score | Consistency | 250 of 51,252 graded inspections | Nothing, because we use the score and not the grade. 228 of them are reopening inspections (visits to a closed restaurant before it opens again), and the city explains why these do not match | None | N1, 4.7 | Recorded |
| I-13 | **Invalid format:** a phone number is not complete, for example `347971056_` | Validity | 223 rows | Nothing. We do not use the phone number | None | N1, 3.4 | Recorded |
| I-14 | **Wrong documentation:** the city's page says that `camis` (the restaurant ID) has 10 digits, but it has 8 | - | All 296,005 rows | Expect 8 digits in our tests | Silver tests | N1, 3.4 | Fixed |
| I-15 | **Undocumented values:** the data has the violation groups 28 and 99, but the city's documents do not explain them | - | 3,804 rows and 1 row | We added them to our dictionary | None | N1, 4.6 | Recorded |
| I-16 | **Undocumented values:** the data has three inspection programs that the city's documents do not explain: Administrative Miscellaneous, Sodium Warning and Accelerated Inspection Program | - | 3 programs | We added them to our dictionary. We do not predict them | None | N1, 4.3 | Recorded |
| I-17 | **Sentinel value:** `bbl` has 10 digits, but only the borough is filled. The block and the lot are zeros, for example `1000000000`. The format is right, so the test for I-02 does not find it | Completeness | 25 rows, 6 restaurants | Change it to empty. Keep the restaurant | Silver | N1, 4.5 | Fixed |
| I-18 | **Sentinel value:** `bin` (the building ID) has only the borough, for example `1000000`. The city calls it a "million BIN". It means that there is no building ID ([source](https://a030-goat.nyc.gov/GOAT/Glossary)) | Completeness | 1,888 rows, 380 restaurants | Change it to empty. Keep the restaurant | Silver | N1, 4.5 | Fixed |
| I-19 | **Sentinel value:** the building number is `0`, `00` or `000` | Completeness | 334 rows, 80 restaurants | Change it to empty. Keep the restaurant | Silver | N1, 4.5 | Fixed |
| I-20 | **Sentinel value:** a missing type of food is written as `Not Listed/Not Applicable` in `cuisine_description` | Completeness | 56 rows | Change it to empty. Keep the restaurant. We keep the value `Other`, because it is a real answer | Silver | N1, 4.3 | Fixed |
| I-21 | **Extra spaces:** some texts have two or more spaces between the words, for example `EAST   14 STREET`. So the same name can look like two different names | Consistency | `street` 39,352 rows, `violation_description` 2,816, `dba` 377 | Change several spaces to one space | Silver | N1, 4.3 | Fixed |
| I-22 | **Different spellings:** the same kind of street name is written in two ways, for example `7 AVENUE` and `SEVENTH AVENUE` | Consistency | Not counted. We saw it in a random sample | Nothing. We only show the street, and we do not use it to join or to group | None | N1, 4.3 | Recorded |
| I-23 | **Conflicting values:** `action` says that no violations were recorded, but the row has a violation code | Consistency | 193 of 2,973 rows with this action | Nothing. We count violations with `violation_code` and not with `action` | None | N1, 4.3 and 4.6 | Recorded |

## 311 food complaints

We profiled four complaint types: `Food Establishment`, `Food Poisoning`, `Mobile Food Vendor` and `Rodent`. The numbers are for all four together. If a number is only for some of them, the row says it.

| ID | Problem | Dimension | How many | What we do | Fixed in | Found in | Status |
|---|---|---|---|---|---|---|---|
| C-01 | **Missing values:** `bbl` is empty. A street corner is not on one piece of land, so it cannot have a `bbl` (**structurally missing data**). For other complaints, we do not know the reason | Completeness | 20,710 of 372,417 rows | Keep the complaint in silver. It cannot reach a restaurant, so it is left out when we join the two tables | Gold | N2, 3.2, 3.3 and 4.1 | Open |
| C-02 | **Sentinel value:** `bbl` has only zeros (`0000000000`) | Completeness | 47 rows | Change it to empty, then handle it like C-01 | Silver | N2, 3.2 | Fixed |
| C-03 | **Mixed time zones:** `:updated_at` is in UTC, and the other dates have no time zone | Consistency | 1 column in UTC, 4 without a time zone | Change `:updated_at` to New York time. We assume that the other dates are in New York time already | Silver | N2, 2.3 | Fixed |
| C-04 | **Empty columns:** some columns have no information | Completeness | 9 of 45 columns. 8 of them are completely empty, and `facility_type` has only empty cells and the text `N/A` | Leave them out | Silver | N2, 4.1 | Fixed |
| C-05 | **Records outside our scope:** some food complaints are not about a restaurant, or do not say what the place is (`Other (Explain Below)`) | - | `Restaurant/Bar/Deli/Bakery` is the place in 90.0% of `Food Establishment` and 77.7% of `Food Poisoning`. The rest is outside our scope | Keep all the places in silver. Gold uses only `Restaurant/Bar/Deli/Bakery`, because this is our own rule | Gold | N2, 4.2 | Open |
| C-06 | **Conflicting values:** `borough` and the first digit of `bbl` do not agree | Consistency | 269 of 351,660 complaints with a `bbl` | Trust the `bbl`. It was right in the three groups that we checked | None | N2, 3.5 | Recorded |
| C-07 | **Many-to-many relationship:** one `bbl` can have many complaints and many restaurants, so we do not know which restaurant a complaint is about | - | 53.2% of the restaurants with a complete `bbl` are alone at their `bbl`. The others share it | Share the complaints equally (**allocation**), and keep the number of restaurants at the `bbl` | Gold | N2, 5.2 | Open |
| C-08 | **Orphaned records:** a complaint does not reach any restaurant in our table | Completeness | Of 82,434 food complaints about restaurants, 65,723 reach a restaurant. The others do not | Do not use the others | Gold | N2, 5.1 | Open |
| C-09 | **Repeated reports:** many people can report the same place. These are not duplicates, because every complaint has its own `unique_key` | - | The city closed 86,407 of 372,417 complaints because it already had one for the same place | Keep all of them. Many reports can be a warning. We test this in the exploratory data analysis (EDA) | None | N2, 3.4 | Recorded |
| C-10 | **Bulk update:** the city can rewrite most of the table on one day | - | 304,152 rows on 26 December 2025 | The download works in pages, so it can also get the whole table | Extract | N2, 4.3 | Fixed |
| C-11 | **Sentinel value:** a missing value is written as the text `N/A` | Completeness | `descriptor_2` 33,724 rows, `location_type` 4. (`facility_type` has it too, see C-04) | Change it to empty | Silver | N2, 4.1 | Fixed |
