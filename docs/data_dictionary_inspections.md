# Data dictionary: NYC restaurant inspections

New York City inspects its restaurants to check that the food is safe. The results are public. This page explains what is in that data, so you can use it without any other document.

- **Dataset:** [DOHMH New York City Restaurant Inspection Results](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j)
- **Published by:** the NYC Department of Health and Mental Hygiene (DOHMH)
- **Updated:** every day
- **API endpoint:** `https://data.cityofnewyork.us/resource/43nn-pn8j.json`

*Source: city document, [dataset page](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j).*

**How to read this page:** each section starts with the facts from the **city documents**, with a link after each fact. After the facts, there is sometimes a short **example**. The people and restaurants in the examples are not real. Some things are not in any document. For these, we write **to be checked in profiling**. We will check them in our notebook first, and then write the answer and the reason here.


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

**What we found:** the real times are longer than this plan. We checked 24,663 initial inspections from January 2024 to December 2025. Only 26.2% of the restaurants with 28 points or more had their next initial inspection within one year. For all restaurants, the median time between two initial inspections is 499 days, about 16 months. (Source: our [profiling notebook](../notebooks/01_profile_inspections.ipynb), December 2026)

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

### The area codes