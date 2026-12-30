# KitchenRadar

**Weekly restaurant inspection risk ranking on live NYC data**

> **Status (December 2026):** both datasets are profiled, and two scripts download the data, check it and save it in Azure. The restaurant inspections are also in Databricks, where dbt cleans and tests them. The 311 complaints are next. We start every step by hand for now. The star schema, the machine learning model and the dashboard are planned. They are not built yet.

## The problem

New York City inspects its restaurants and gives each inspection a score. A lower score is better. A score of 0 to 13 is an A, 14 to 27 is a B, and 28 or more is a C [[1]](https://www.nyc.gov/site/doh/business/food-operators/letter-grading-for-restaurants.page).

In fiscal year 2026, the city inspected **71.0%** of its restaurants. The target was 100%. The city says the reason is "ongoing staffing constraints" [[2]](https://nyc.gov/assets/operations/downloads/pdf/mmr2026/dohmh.pdf).

The data shows the same problem. The city visits each restaurant in rounds. The first visit of a round is the **initial inspection**. If the score is 14 or more, there is a second visit, the **re-inspection**. After a score of 28 or more, the city plans to start the next round 3 to 5 months after the re-inspection [[6]](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx). But only **26.2%** of these inspections were followed by the next initial inspection within one year. About 74% were not. This is our own result, from section 5.4 of the [profiling notebook](notebooks/01_profile_inspections.ipynb).

So the question is: **if the city cannot visit every restaurant, which ones should it visit first?**

The full story, with the evidence, is in [Why this matters](docs/why_this_matters.md).

## The solution

KitchenRadar will give every restaurant a risk score each week. The risk score is the predicted probability that the restaurant gets 28 or more points at its next routine initial inspection. This is a **binary classification** problem, and the predictions are used for **ranking**.

## How success is measured

Three approaches will be compared on the same test data:

1. **Random baseline:** visit restaurants in random order.
2. **Previous-score rule:** visit the restaurants with the highest previous score first. The city's own schedule uses a similar idea: restaurants with a low score are inspected less often [[3]](https://www.nyc.gov/assets/doh/downloads/pdf/rii/inspection-cycle-and-letter-grading.pdf).
3. **Our model:** visit the restaurants with the highest predicted risk first.

The main metric is the **capture rate (recall at K)**. K is the number of initial inspections that the city can do in one week. We measured it from the data: the median of the last 52 weeks is 306.5, so **K = 300**. The capture rate is the share of all C-range inspections that are found in the top K of the list.

The model is useful only if its capture rate is higher than the previous-score rule.

## Data sources

| Source | Grain (what one row means) | Used for |
|---|---|---|
| DOHMH Restaurant Inspection Results [[4]](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j) | One violation at one inspection | Scores, violations and restaurant details |
| 311 Service Requests, food complaints only [[5]](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9) | One complaint | Food complaints about the restaurant's building |

Both datasets are public on NYC Open Data and are read through an API. What we found in the data is in the [data profiling report](docs/data_profiling.md), and every problem is in the [data quality issue log](docs/data_issues.md).

## Planned architecture

![KitchenRadar planned architecture: two APIs, Python, Azure Data Lake Storage, Databricks and dbt, scikit-learn and MLflow, and Looker Studio, orchestrated by Airflow](docs/images/architecture.png)

The first part, from the two APIs to the raw files in **Azure Data Lake Storage**, is built. [How we get the data](docs/data_extraction.md) explains how it works, and how we check that nothing is missing.

The second part is built for the restaurant inspections. The tables are in **Databricks** (Free Edition), in the layers **bronze**, **silver** and **gold**. dbt builds silver and runs 17 tests. Gold is planned. [How we load, clean and test the data](docs/data_layers.md) explains it, and the [runbook](docs/runbook.md) says what to do when something fails.

Apache Airflow, running in Docker, will orchestrate the full pipeline as one weekly DAG. It will run every Sunday night, so the new list is ready on Monday.

## How to run it

You need [uv](https://docs.astral.sh/uv/) and a free [NYC Open Data app token](https://dev.socrata.com/docs/app-tokens).

```bash
git clone https://github.com/MahdhiS/kitchen-radar.git
cd kitchen-radar
uv sync
cp .env.example .env
```

Open the `.env` file and do two things:

1. Add your app token.
2. Delete the line `RAW_FOLDER`. Then the files are saved on your computer, in `data/raw/`, and you do not need an Azure account.

Then run this script. It gets 5 rows from the API, to check that the setup works:

```bash
uv run python scripts/fetch_5_rows.py
```

These two scripts download the real data:

```bash
uv run python scripts/extract_inspections.py
uv run python scripts/extract_complaints.py
```

This command runs the tests:

```bash
uv run pytest
```

**To save the files in Azure**, put the address of your own container in `RAW_FOLDER`, as in `.env.example`, and sign in with `az login`. Your account needs the role Storage Blob Data Contributor on the container.

### Load and clean the inspections in Databricks

You need a free account for [Databricks Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition).

1. In Databricks, create two catalogs: `kitchen_radar` and `kitchen_radar_dev`.
2. Run these two lines in the SQL editor:

```sql
create schema if not exists kitchen_radar.bronze;
create volume if not exists kitchen_radar.bronze.files;
```

3. Create a [personal access token](https://docs.databricks.com/aws/en/dev-tools/auth/pat) with the scopes `sql` and `files`.
4. Fill in the three lines that start with `DATABRICKS` in your `.env` file.

Then load the newest file, and build and test silver in dev:

```bash
uv run python scripts/load_inspections.py
cd kitchen_radar_dbt
uv run dbt build
```

`uv run dbt build --target prod` does the same for the real tables.

## Roadmap

- [x] Project setup and first API request
- [x] Data profiling of the two sources
- [x] Extract the raw data to Azure Data Lake Storage
- [ ] Load it into Databricks, clean it and test it with dbt (the inspections are done, the complaints are next)
- [ ] Build the star schema, with history (SCD Type 2)
- [ ] Orchestrate the pipeline with Airflow
- [ ] Exploratory data analysis (EDA)
- [ ] Train and compare the models, tracked with MLflow
- [ ] Weekly scoring, dashboard and model monitoring
- [ ] CI with GitHub Actions, and final documentation

## Sources

All sources were read in December 2026.

1. NYC Health Department, *Letter Grading for Restaurants*. https://www.nyc.gov/site/doh/business/food-operators/letter-grading-for-restaurants.page
2. City of New York, *Mayor's Management Report*, Fiscal 2026, chapter on the Department of Health and Mental Hygiene, Goal 3b. https://nyc.gov/assets/operations/downloads/pdf/mmr2026/dohmh.pdf
3. NYC Health Department, *Inspection Cycle Overview*. https://www.nyc.gov/assets/doh/downloads/pdf/rii/inspection-cycle-and-letter-grading.pdf
4. NYC Open Data, *DOHMH New York City Restaurant Inspection Results*, dataset `43nn-pn8j`. https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j
5. NYC Open Data, *311 Service Requests from 2020 to Present*, dataset `erm2-nwe9`. https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9
6. NYC Health Department, *About Restaurant Inspection Data from NYC Open Data* (Word file on the dataset page). https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx
