# Data dictionary: NYC restaurant inspections

New York City inspects its restaurants to check that the food is safe. The results are public. This page explains what is in that data, so you can use it without any other document.

- **Dataset:** [DOHMH New York City Restaurant Inspection Results](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j)
- **Published by:** the NYC Department of Health and Mental Hygiene (DOHMH)
- **Updated:** every day
- **API endpoint:** `https://data.cityofnewyork.us/resource/43nn-pn8j.json`

*Source: city document, [dataset page](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j).*

**How to read this page:** each section starts with the facts from the **city documents**, with a link after each fact. After the facts, there is sometimes a short **example**. The people and restaurants in the examples are not real. Some things are not in any document. We checked these in our [profiling notebook](../notebooks/01_profile_inspections.ipynb), and we write **What we found** next to them.


## 1. How a restaurant inspection works

1. **An inspector visits the restaurant without telling the owner before.** "Every restaurant in NYC receives an unannounced inspection at least once a year." The first visit is the **initial inspection**. (Sources: [Operating a Restaurant](https://www.nyc.gov/site/doh/business/food-operators/operating-a-restaurant.page) and [NYC Health Code, Chapter 23](https://www.nyc.gov/assets/doh/downloads/pdf/about/healthcode/health-code-chapter23.pdf), section 23-01)
2. **Each problem is a violation, and violations add points.** The total is the **score**. A lower score is better. (Source: [NYC Health Code, Chapter 23](https://www.nyc.gov/assets/doh/downloads/pdf/about/healthcode/health-code-chapter23.pdf), section 23-02)
3. **0 to 13 points on the initial inspection gives an A.** (Source: [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx))
4. **14 points or more on the initial inspection gives no grade yet.** The inspector comes back for a **re-inspection**, "no less than 7 days after the initial inspection". (Source: [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx))
5. **The re-inspection decides the grade.** (Source: [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx))

| Score at the re-inspection | Grade |
|---|---|
| 0 to 13 | A |
| 14 to 27 | B |
| 28 or more | C |

6. **The owner can "argue their case at an administrative hearing".** This is called **adjudication**. The score can change after it. (Source: [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx))

### When is the next inspection?

It depends on the higher score of the two visits:

| Higher score | Next initial inspection |
|---|---|
| 0 to 13 | About 12 months later |
| 14 to 27 | 5 to 7 months after the re-inspection |
| 28 or more | 3 to 5 months after the re-inspection |

*Source: city document, [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx).*

**What we found:** the real times are longer than this plan. We checked 24,663 initial inspections from January 2024 to December 2025. Only 26.2% of the inspections with 28 points or more were followed by the next initial inspection within one year. For all restaurants, the median time between two initial inspections is 499 days, about 16 months. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)

## 2. What one row means

**One row is one violation found at one inspection.** This is the **grain** of the table. The city explains it like this:

- **An inspection with more than one violation has more than one row.** "Values for associated fields are repeated for each additional violation record." So the same score is in every row of that inspection. Do not add the scores together. (Source: [dataset page](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j))
- **An inspection with no violations has one row.** (Source: [dataset page](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j))
- **A new restaurant that is not inspected yet also has a row.** Its inspection date is `1900-01-01`. This is not a real date. (Source: [dataset page](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j))

**What we found:** 4,153 rows have the date `1900-01-01`, and they belong to 4,153 different restaurants. So each of these restaurants has only one row. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)

### Example

| Restaurant | Inspection date | Inspection type | Violation | Score | Grade |
|---|---|---|---|---|---|
| Taco Shop | 3 March 2026 | Initial | Mice | 30 | |
| Taco Shop | 3 March 2026 | Initial | Cold food is too warm | 30 | |
| Taco Shop | 3 March 2026 | Initial | Conditions that attract pests | 30 | |
| Taco Shop | 24 March 2026 | Re-inspection | Dirty surface | 5 | A |
| Pizza Place | 5 April 2026 | Initial | | 0 | A |
| New Cafe | 1 January 1900 | | | | |

Taco Shop has four rows but only two inspections. Its first inspection has 30 points, not 90. Pizza Place had no violations, and New Cafe is not inspected yet.

## 3. The columns

### The restaurant

| Column | What it tells you | Example |
|---|---|---|
| `camis` | The ID number of the restaurant. Use this to count restaurants, because two restaurants can have the same name | `50012345` |
| `dba` | The name of the restaurant. DBA means "doing business as" | `TACO SHOP` |
| `cuisine_description` | The type of food. The owner gives this information, and it is optional | `Mexican` |
| `phone` | The phone number | `2125550100` |

*Source: city document, [Restaurant Inspection Data Dictionary](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/ec33d2c8-81f5-499a-a238-0213a38239cd?download=true&filename=RestaurantInspectionDataDictionary_09242018.xlsx) (Excel file).*

**What we found:** every `camis` has 8 digits. The city's [dataset page](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j) says "10-digit integer", but this is not true in the data. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)

**What we found:** in `cuisine_description`, 56 rows have the text `Not Listed/Not Applicable`. It means that the type of food is missing, so our pipeline changes it to empty. We keep the value `Other`, because it is a real answer. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), section 4.3, December 2026)

### The address

| Column | What it tells you | Example |
|---|---|---|
| `boro` | The borough. New York City has five: Manhattan, Bronx, Brooklyn, Queens and Staten Island | `Queens` |
| `building` | The building number in the address | `120` |
| `street` | The street name | `MAIN STREET` |
| `zipcode` | The zip code (postal code) | `11101` |
| `latitude`, `longitude` | The position on a map | `40.7448`, `-73.9350` |
| `location` | The same position, saved as one point | `POINT (-73.9350 40.7448)` |

*Source: city document, [Restaurant Inspection Data Dictionary](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/ec33d2c8-81f5-499a-a238-0213a38239cd?download=true&filename=RestaurantInspectionDataDictionary_09242018.xlsx) (Excel file). The city does not explain the map columns (`latitude`, `longitude`, `location`). Their meaning is clear from the values.*

**What we found:** `boro` also has the value `0`, which means that the borough is missing. It appears for 21 inspected restaurants, and all their location columns are empty too. Our pipeline changes `0` to empty and keeps these restaurants. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)

**What we found:** two more values mean "missing". The position is `0`, `0` for 354 inspected restaurants. The text `N/A` is in `dba` (2 rows), `building` (64 rows) and `street` (61 rows). Our pipeline changes both to empty. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)

**What we found:** the building number is `0`, `00` or `000` in 334 rows (80 restaurants). A house number cannot be 0, so we think that these values mean "missing". The city does not explain them. Our pipeline changes them to empty and keeps the restaurants. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), section 4.5, December 2026)

**What we found:** some texts have extra spaces between the words, for example `EAST   14 STREET`. They are in `street` (39,352 rows), `violation_description` (2,816 rows) and `dba` (377 rows). A computer reads the same name with one space and with three spaces as two different names, so our pipeline changes several spaces to one space. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), section 4.3, December 2026)

**Our decision:** the clean table does not have the column `location`, because it repeats `latitude` and `longitude`.

### The area codes

The city uses these codes to describe the same address in different ways. In this project, the important one is `bbl`.

| Column | What it tells you | Example |
|---|---|---|
| `bbl` | The ID of the piece of land (Borough, Block and Lot). It has 10 digits: 1 for the borough, 5 for the block and 4 for the lot. The borough codes are 1 Manhattan, 2 Bronx, 3 Brooklyn, 4 Queens and 5 Staten Island. The 311 complaints also have this ID, so we use it to **join** the two datasets | `4002780001` |
| `bin` | The ID of the building (Building Identification Number). It has 7 digits | `4003534` |
| `community_board` | The community district. The first digit is the borough | `402` |
| `council_district` | The City Council district | `26` |
| `census_tract` | A small area used to count the population | `017900` |
| `nta` | The neighborhood (Neighborhood Tabulation Area). It is a group of census tracts | `QN31` |

*Source for the area codes: NYC Department of City Planning: [PLUTO Data Dictionary](https://s-media.nyc.gov/agencies/dcp/assets/files/pdf/data-tools/bytes/pluto_datadictionary.pdf), [Geosupport User Guide](https://nycplanning.github.io/Geosupport-UPG/appendices/appendix03/) and [Neighborhood Tabulation Areas](https://data.cityofnewyork.us/d/8ius-dhrr).*

**What we found:** 604 of 31,519 restaurants (1.9%) have a `bbl` with only one digit, the borough code. The block and lot are missing, so our pipeline treats these values as empty. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)

**What we found:** two codes can have the right number of digits and still be empty. Only the borough is filled, and the rest is zeros:

| Column | Example | How many |
|---|---|---|
| `bbl` | `1000000000` | 25 rows, 6 restaurants |
| `bin` | `1000000` | 1,888 rows, 380 restaurants |

For `bin`, the city calls such a number a "million BIN". It means that there is no building ID ([city glossary](https://a030-goat.nyc.gov/GOAT/Glossary)). Our pipeline changes both to empty. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), section 4.5, December 2026)

### The inspection

| Column | What it tells you | Example |
|---|---|---|
| `inspection_date` | The date of the visit. `1900-01-01` means "not inspected yet" | `2026-03-03` |
| `inspection_type` | Why the inspector came. Section 4 explains the values | `Cycle Inspection / Initial Inspection` |
| `action` | How the visit ended. Section 5 explains the values | `Violations were cited in the following area(s).` |
| `score` | The total points of the inspection. Lower is better | `30` |
| `grade` | The grade. It is often empty, because many inspections do not give a grade. Section 5 explains the values | `A` |
| `grade_date` | The date when the grade was given | `2026-03-24` |

*Source: city document, [Restaurant Inspection Data Dictionary](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/ec33d2c8-81f5-499a-a238-0213a38239cd?download=true&filename=RestaurantInspectionDataDictionary_09242018.xlsx) (Excel file).*

### The violation

| Column | What it tells you | Example |
|---|---|---|
| `violation_code` | The short code of the violation. The number is the group and the letter is the exact violation | `04L` |
| `violation_description` | The violation in words | `Evidence of mice or live mice...` |
| `critical_flag` | How serious the violation is. `Critical` violations are the most likely to make people sick | `Critical` |

The first two digits of the code show the group:

| Code starts with | Group |
|---|---|
| 02 to 07 | Critical violations |
| 08 to 10 | General violations (less serious) |
| 15 to 22 | Special programs and paperwork. These do not add points to the score |

*Sources: the columns are from a city document, [Restaurant Inspection Data Dictionary](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/ec33d2c8-81f5-499a-a238-0213a38239cd?download=true&filename=RestaurantInspectionDataDictionary_09242018.xlsx) (Excel file). The groups 02 to 10 are from [NYC Health Code, Chapter 23](https://www.nyc.gov/assets/doh/downloads/pdf/about/healthcode/health-code-chapter23.pdf), Appendix 23-A. The group 15 to 22 is from [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx) (Word file).*

**What we found:** the data has two groups that are not in these documents. Group 28 (3,804 rows) has general rules, such as a missing contract with a pest management company. Group 99 has only one row, "Other general". (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)

### The update information

| Column | What it tells you | Example |
|---|---|---|
| `record_date` | The day when the city made this copy of the data | `2026-12-21` |
| `:updated_at` | The time when the row was last updated on the website. You only get this column if you ask for it in the API request | `2026-12-21T23:05:32` |

*Sources: city document, [Restaurant Inspection Data Dictionary](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/ec33d2c8-81f5-499a-a238-0213a38239cd?download=true&filename=RestaurantInspectionDataDictionary_09242018.xlsx) (Excel file), and [System Fields](https://dev.socrata.com/docs/system-fields.html) for `:updated_at`.*

**What we found:** the city rewrites the whole table each time. On 23 December 2026, all 295,976 rows had an update time between 23:15 and 23:21 (UTC) on 22 December, even the oldest inspections. The documentation describes this case: after a full replace, "all of its records will be updated within a short period of time" ([System Fields](https://dev.socrata.com/docs/system-fields)). So `:updated_at` does not show which rows really changed. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)

**When does the city rewrite the table?** We checked it on four days. Each time, the rewrite took a few minutes, shortly after 23:00 UTC:

| Checked on | Rows | All rows were updated (UTC) |
|---|---|---|
| 20 December 2026 (during planning) | 295,672 | 18 December, 23:05 to 23:11 |
| 22 December 2026 (during planning) | 296,005 | 21 December, 23:05 to 23:12 |
| 23 December 2026 | 295,976 | 22 December, 23:15 to 23:21 |
| 26 December 2026 | 296,214 | 25 December, 23:04 to 23:08 |

*Sources: the first three rows are in our [profiling notebook](../notebooks/01_profile_inspections.ipynb), section 6. The last row is the output of [check_update_time.py](../scripts/check_update_time.py).*

**Our decision:** we do not download the table at this time, because it can change while we read it. Four days are not a proof that the time is always the same, so our script also counts the rows before and after the download.

## 4. The types of visit

The column `inspection_type` has two parts, separated by a slash: **the inspection program / the type of visit**. For example, `Cycle Inspection / Initial Inspection`. (Source: [Restaurant Inspection Data Dictionary](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/ec33d2c8-81f5-499a-a238-0213a38239cd?download=true&filename=RestaurantInspectionDataDictionary_09242018.xlsx))

### The main values

| Value | What it means | Source |
|---|---|---|
| `Pre-permit (Non-operational)` | An inspection before the restaurant is open | [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx) and [Food Service Establishment Permit](https://nyc-business.nyc.gov/nycbusiness/description/food-service-establishment-permit) |
| `Pre-permit (Operational)` | The restaurant is already open, but it is still waiting for its permit inspection. An owner can open 22 days after applying, and the inspector comes later without telling them before | [Food Service Establishment Permit](https://nyc-business.nyc.gov/nycbusiness/description/food-service-establishment-permit) |
| `Cycle Inspection` | The regular inspections of a restaurant. Each round of visits is one **cycle** | [NYC Health Code, Chapter 23](https://www.nyc.gov/assets/doh/downloads/pdf/about/healthcode/health-code-chapter23.pdf), section 23-01 |
| `Initial Inspection` | The first visit in a cycle | [NYC Health Code, Chapter 23](https://www.nyc.gov/assets/doh/downloads/pdf/about/healthcode/health-code-chapter23.pdf), section 23-01 |
| `Re-inspection` | The second visit, if the first score was 14 or more | [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx) |
| `Reopening Inspection` | A visit to a closed restaurant "before it is allowed to resume operations" | [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx) |
| `Compliance Inspection` | An extra visit, because "certain uncorrected violations" were not fixed | [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx) |
| Special programs, such as `Smoke-Free Air Act` and `Calorie Posting` | Inspections for other rules. They do not give a grade | [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx) |

The **permit** is the city's permission to serve food. The owner must renew it every year. (Source: [Food Service Establishment Permit](https://nyc-business.nyc.gov/nycbusiness/description/food-service-establishment-permit))

**What we found:** the `1900-01-01` row is for restaurants that "have not yet received an inspection". No restaurant has both this row and a real inspection, so the row seems to disappear after the first inspection. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)

**What we found:** the data has three inspection programs that are not in the city's list from 2018: `Administrative Miscellaneous`, `Sodium Warning` and `Accelerated Inspection Program`. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)

### Example

This is New Cafe, from its permit to its second cycle:

| Date | `inspection_type` | Score | In simple words |
|---|---|---|---|
| 1 Jan 1900 | *(empty)* | | It applied for a permit. No visit yet |
| 10 Jan 2025 | Pre-permit (Operational) / Initial Inspection | 12 | The inspection for the permit |
| 5 Dec 2025 | Cycle Inspection / Initial Inspection | 30 | The first regular visit. The score is bad |
| 2 Jan 2026 | Cycle Inspection / Re-inspection | 10 | The second visit. The problems are fixed |
| 20 Apr 2026 | Cycle Inspection / Initial Inspection | 9 | A new cycle starts |

### Which visits KitchenRadar predicts

KitchenRadar helps the city choose **which restaurant to visit first**. So it predicts only the visits where the city has this choice.

| Visit | What causes it | Do we predict it? |
|---|---|---|
| **Cycle / Initial Inspection** | The regular visit is due. The city chooses the order | **Yes** |
| Pre-permit | The restaurant applied for a permit | No |
| Re-inspection | The last score was 14 or more | No |
| Reopening Inspection | The restaurant was closed | No |

The other visits happen anyway, so a risk score does not help there. We still keep their scores, because they are useful **features** (history) for the next prediction.

This is our own decision. The causes of the visits are from the table above.

## 5. How a visit ends

Two columns show the result: `action` says how the visit ended, and `grade` says which grade the restaurant got.

### The values of `action`

| Value, in short | Meaning |
|---|---|
| Violations were cited | The inspector found problems |
| No violations were recorded | The inspector found no problems |
| Establishment Closed | The city closed the restaurant |
| Establishment re-closed | The city closed it again |
| Establishment re-opened | The restaurant can open again |
| *(empty)* | The restaurant is not inspected yet |

*Source: city document, [Restaurant Inspection Data Dictionary](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/ec33d2c8-81f5-499a-a238-0213a38239cd?download=true&filename=RestaurantInspectionDataDictionary_09242018.xlsx).*

### The values of `grade`

| Value | Meaning |
|---|---|
| A, B, C | The grade. A is the best |
| Z | Grade pending: the final grade is not decided yet |
| P | Grade pending, after a closed restaurant opened again |
| N | Not graded yet |
| *(empty)* | This visit has no grade |

*Source: city document, [Restaurant Inspection Data Dictionary](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/ec33d2c8-81f5-499a-a238-0213a38239cd?download=true&filename=RestaurantInspectionDataDictionary_09242018.xlsx).*

### Why our label uses the score and not the grade

- **A bad initial inspection has no grade.** "While scores are provided on initial inspection, grades are not unless the score is less than or equal to 13." (Source: [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx))
- So if we use the grade, we miss the worst initial inspections.
- **Our label** is 1 when the score is 28 or more, and 0 when it is lower. This is our own decision.

**What we found:** 8,304 of the 46,791 inspections of the type `Cycle Inspection / Initial Inspection` have a score of 28 or more. So the **base rate** of our label is 17.7%. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)

### Example

This is Taco Shop in a very bad month:

| Date | Visit | `action` | Score | `grade` |
|---|---|---|---|---|
| 1 June | Initial Inspection | Establishment Closed | 60 | *(empty)* |
| 4 June | Reopening Inspection | Establishment re-opened | 5 | P |
| 25 June | Re-inspection | Violations were cited | 16 | Z |

The worst visit, on 1 June, has a score but no grade.

## 6. The data changes after the inspection

- **Scores can change, even months later.** "Scores current as of today may be revised due to adjudication in subsequent weeks or months." (Source: [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx))
- **Rows can disappear.** "If a violation is dismissed on adjudication, it is removed from the dataset." *Dismissed* means cancelled. (Source: [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx))
- **Closed businesses disappear.** "Restaurants that go out of business are removed." (Source: [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx))
- **The table shows only the latest version.** A score is "post-adjudicated" if the hearing is finished, and "pre-adjudicated" if the restaurant is still waiting. (Source: [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx))

### Why does a score change?

1. After the inspection, the owner can get a **summons**. This is an official letter with the violations and a hearing date. (Source: [Responding to a Summons](https://www.nyc.gov/assets/oath/downloads/pdf/outreach-infographic-webversion-Jan2026-EN-ada.pdf))
2. The owner can **settle**: accept the violations and pay a lower fine. (Source: [Settling Violations](https://www.nyc.gov/site/doh/business/violations.page))
3. Or the owner can go to a **hearing** at OATH, the city's office for hearings. If a violation is dismissed there, the score can go down. (Sources: [Responding to a Summons](https://www.nyc.gov/assets/oath/downloads/pdf/outreach-infographic-webversion-Jan2026-EN-ada.pdf) and [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx))

### Example

Noodle House had one inspection, on 1 March. We download the data three times:

| We download in | What the data shows | What happened |
|---|---|---|
| March | 3 rows, score **30** | The result of the inspection |
| August | 2 rows, score **24** | One violation was dismissed at the hearing |
| December | No rows | Noodle House closed for good |

### What KitchenRadar does

1. **We save a full copy of the data every week,** called a **snapshot**. We never overwrite an old snapshot. The city rewrites the whole table and also deletes rows, so we compare the snapshots to find what changed.
2. **We use the first score that we see for the label,** the value that our model predicts. It shows what the inspector found on that day.

**One limit:** we have snapshots only from the start of this project. For older inspections, we only have the score that the city shows today, and some of these scores were changed after a hearing.

Weekly snapshots and using the first score are our own decisions. The city also uses "pre-adjudicated scores" to plan the next inspection. (Source: [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx))

### Other limits

- **The data goes back up to three years** before the last inspection of each restaurant. (Source: [dataset page](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j)) **What we found:** the older years are not complete. The table has only 99 initial inspections from 2019, but 12,377 from 2024. Closed restaurants are removed too, so we only see the restaurants that are still open. This is called **survivorship bias**. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)
- **The score and the grade do not always match,** "because of limitations or errors in the data systems". (Source: [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx)) **What we found:** only 250 of 51,252 graded inspections (0.5%) do not match, and 228 of them are reopening inspections. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)
- **A few scores are too low.** A critical violation gives at least 5 points. (Source: [How We Score and Grade](https://www.nyc.gov/assets/doh/downloads/pdf/rii/how-we-score-grade.pdf)) **What we found:** 56 of the 46,791 initial inspections (0.1%) have a critical violation but a score below 5, and 35 of them are from 2022. We do not know the reason. We do not use these inspections for the label, but we keep their rows in the raw data. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)
- **The table has no inspection ID.** We use three columns together to identify one inspection: `camis` + `inspection_date` + `inspection_type`. This is called a **composite key**. The first two columns are not enough: in 8,323 of 84,265 groups (about 10%), one restaurant had more than one type of inspection on the same day. With all three columns, we have 93,050 inspections, and each one has only one score. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)

## 7. How to load the data

Some columns look like numbers, but they are codes. Read them as **text**: `camis`, `zipcode`, `phone`, `bbl`, `bin`, `community_board`, `council_district` and `census_tract`. If you read them as numbers, you can lose the zeros at the start. For example, `017900` becomes `17900`.

*Sources: the city reads `ZIPCODE` as text in its own example code, in [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx) (Word file).*

## 8. All city documents in one place

We read all of them in December 2026.

| Source | What we used it for |
|---|---|
| [Dataset page on NYC Open Data](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j) | The grain, and the meaning of `1900-01-01` |
| [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx) (Word file), DOHMH | The inspection process, the grades, and how the data changes |
| [Restaurant Inspection Data Dictionary](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/ec33d2c8-81f5-499a-a238-0213a38239cd?download=true&filename=RestaurantInspectionDataDictionary_09242018.xlsx) (Excel file), DOHMH | The meaning of the columns and their values |
| [NYC Health Code, Chapter 23](https://www.nyc.gov/assets/doh/downloads/pdf/about/healthcode/health-code-chapter23.pdf) | The points, the grades and the violation codes |
| [How We Score and Grade](https://www.nyc.gov/assets/doh/downloads/pdf/rii/how-we-score-grade.pdf), NYC Health Department | The points of a critical violation |
| [PLUTO Data Dictionary](https://s-media.nyc.gov/agencies/dcp/assets/files/pdf/data-tools/bytes/pluto_datadictionary.pdf), NYC Department of City Planning | `bbl`, `community_board`, `council_district` |
| [Geosupport User Guide, Appendix 3](https://nycplanning.github.io/Geosupport-UPG/appendices/appendix03/), NYC Department of City Planning | `bin`, `census_tract` |
| [2010 Census Tract to Neighborhood Tabulation Area table](https://data.cityofnewyork.us/d/8ius-dhrr), NYC Department of City Planning | `nta` |
| [City glossary](https://a030-goat.nyc.gov/GOAT/Glossary), NYC Department of City Planning | The "million BIN" |
| [Operating a Restaurant](https://www.nyc.gov/site/doh/business/food-operators/operating-a-restaurant.page), NYC Health Department | Inspections are unannounced, at least once a year |
| [Food Service Establishment Permit](https://nyc-business.nyc.gov/nycbusiness/description/food-service-establishment-permit), NYC Business | The permit |
| [Settling Violations](https://www.nyc.gov/site/doh/business/violations.page), NYC Health Department | What an owner can do after an inspection |
| [Responding to a Summons](https://www.nyc.gov/assets/oath/downloads/pdf/outreach-infographic-webversion-Jan2026-EN-ada.pdf), OATH | The hearing |
| [System Fields](https://dev.socrata.com/docs/system-fields.html), Socrata | `:updated_at` |
