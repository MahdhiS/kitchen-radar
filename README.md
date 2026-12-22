# KitchenRadar

**Weekly restaurant inspection risk ranking on live NYC data**

> **Status (December 2026):** setup is done, and data profiling of the two sources has started. The data pipeline and the machine learning model are planned. They are not built yet.

## The problem

New York City inspects its restaurants and gives each inspection a score. A lower score is better. A score of 0 to 13 is an A, 14 to 27 is a B, and 28 or more is a C [[1]](https://www.nyc.gov/site/doh/business/food-operators/letter-grading-for-restaurants.page).

In fiscal year 2026, the city inspected **71.0%** of its restaurants. The target was 100%. The city says the reason is "ongoing staffing constraints" [[2]](https://nyc.gov/assets/operations/downloads/pdf/mmr2026/dohmh.pdf).

So the question is: **if the city cannot visit every restaurant, which ones should it visit first?**

## The solution

KitchenRadar will give every restaurant a risk score each week. The risk score is the predicted probability that the restaurant gets 28 or more points at its next routine initial inspection. This is a **binary classification** problem, and the predictions are used for **ranking**.

## How success is measured

Three approaches will be compared on the same test data:

1. **Random baseline:** visit restaurants in random order.
2. **Previous-score rule:** visit the restaurants with the highest previous score first. The city's own schedule uses a similar idea: restaurants with a low score are inspected less often [[3]](https://www.nyc.gov/assets/doh/downloads/pdf/rii/inspection-cycle-and-letter-grading.pdf).
3. **Our model:** visit the restaurants with the highest predicted risk first.

The main metric is the **capture rate (recall at K)**. K is the number of inspections the city can do in one period. The capture rate is the share of all C-range inspections that are found in the top K of the list.

The model is useful only if its capture rate is higher than the previous-score rule.

## Data sources

| Source | Grain (what one row means) | Used for |
|---|---|---|
| DOHMH Restaurant Inspection Results [[4]](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j) | One violation at one inspection | Scores, violations and restaurant details |
| 311 Service Requests, food complaints only [[5]](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9) | One complaint | Food complaints about the restaurant's building |

Both datasets are public on NYC Open Data and are read through an API.

## Planned architecture

![KitchenRadar planned architecture: two APIs, Python, Cloud Storage, BigQuery and dbt, scikit-learn and MLflow, and Looker Studio, orchestrated by Airflow](docs/images/architecture.png)

Apache Airflow, running in Docker, will orchestrate the full pipeline as one weekly DAG. It will run every Sunday night, so the new list is ready on Monday.

## How to run it

You need [uv](https://docs.astral.sh/uv/) and a free [NYC Open Data app token](https://dev.socrata.com/docs/app-tokens).

```bash
git clone https://github.com/MahdhiS/kitchen-radar.git
cd kitchen-radar
uv sync
cp .env.example .env
```

Add your app token to the `.env` file. Then run this script. It gets 5 rows from the API, to check that the setup works:

```bash
uv run python scripts/fetch_5_rows.py
```

## Roadmap

- [x] Project setup and first API request
- [ ] Data profiling of the two sources
- [ ] Extract raw data to Cloud Storage every week
- [ ] Load to BigQuery and build staging models with dbt
- [ ] Build the star schema, with history (SCD Type 2)
- [ ] Orchestrate the pipeline with Airflow
- [ ] Exploratory data analysis (EDA)
- [ ] Train and compare the models, tracked with MLflow
- [ ] Weekly scoring, dashboard and model monitoring
- [ ] CI with GitHub Actions, and final documentation

## Sources

All sources were read in December 2026.

1. NYC Health Department, *Letter Grading for Restaurants*. https://www.nyc.gov/site/doh/business/food-operators/letter-grading-for-restaurants.page
2. City of New York, *Mayor's Management Report*, Fiscal 2026, chapter on the Department of Health and Mental Hygiene, page 193. https://nyc.gov/assets/operations/downloads/pdf/mmr2026/dohmh.pdf
3. NYC Health Department, *Inspection Cycle Overview*. https://www.nyc.gov/assets/doh/downloads/pdf/rii/inspection-cycle-and-letter-grading.pdf
4. NYC Open Data, *DOHMH New York City Restaurant Inspection Results*, dataset `43nn-pn8j`. https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j
5. NYC Open Data, *311 Service Requests from 2020 to Present*, dataset `erm2-nwe9`. https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9