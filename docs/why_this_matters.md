# Why this matters

## 1. The city cannot inspect every restaurant

Every day, people trust restaurants to prepare their food safely. But how can the city protect that trust when it cannot inspect every restaurant?

When a restaurant does not handle food safely, people can get sick. From 2012 to 2022, New York City confirmed **268 outbreaks** of foodborne illness (food poisoning) in its restaurants and other places that serve food or drinks. An outbreak means that two or more people get sick from the same food or drink. The city also warns that the real number is probably higher, because many people do not report it.

![Text from the city's page: 268 confirmed outbreaks from 2012 to 2022, and the true number was likely higher](images/why_1_food_poisoning_outbreaks.png)

*Source: [NYC Health Department, Tracking food poisoning outbreaks in NYC restaurants](https://a816-dohbesp.nyc.gov/IndicatorPublic/data-stories/food-safety-101/)*

This is why the city inspects restaurants. Its goal is to "reduce the threat of foodborne illness", and its target is to inspect 100% of restaurants every year.

In fiscal year 2019, the city came very close to this target. It inspected **99.5%** of its restaurants.

![Table from the 2019 report: 99.5% of restaurants were inspected in fiscal year 2019](images/why_2_inspected_2019.png)

*Source: [Mayor's Management Report 2019, Goal 3b](https://www.nyc.gov/assets/operations/downloads/pdf/mmr2019/dohmh.pdf)*

But in fiscal year 2026, it inspected only **71.0%**. The city gives the reason: "ongoing staffing constraints". In other words, there are not enough inspectors.

![Text and table from the 2026 report: 71.0% of restaurants were inspected, because of ongoing staffing constraints](images/why_3_inspected_2026.png)

*Source: [Mayor's Management Report 2026, Goal 3b](https://nyc.gov/assets/operations/downloads/pdf/mmr2026/dohmh.pdf)*

**What this means:** about 3 in 10 restaurants were not inspected during that year. This does not mean that they were safe. It means that the city could not visit everyone.

![7 of 10 restaurants were inspected in fiscal year 2026, and about 3 of 10 were not](images/why_4_not_inspected.png)

When the city cannot inspect everyone, choosing who gets inspected first becomes a public health decision.

## 2. Even the worst restaurants wait too long

The problem is not only how many restaurants the city can inspect. It is also whether it visits the right restaurants at the right time.

An inspection gives a restaurant a score. More violations, or more serious violations, give a higher score. A score of 28 or more puts a restaurant in the worst group (grade C).

The city's plan says that after a score of 28 or more, the next round of inspections should begin 3 to 5 months after the re-inspection.

*Source: [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx), NYC Health Department*

But what really happens?

We checked the city's own inspection data. We took 4,444 initial inspections with a score of 28 or more. Only **26.2%** of them were followed by another initial inspection within one year. **About 74% were not.**

![After a score of 28 or more, 26.2% had the next initial inspection within one year and about 74% did not](images/waiting_time.png)

*Source: our own result, [notebook 1](../notebooks/01_profile_inspections.ipynb), section 5.4*

This does not mean that nobody visited these restaurants during that year. The city also does re-inspections after a bad score. We measure the time until the next full round of inspections begins.

**What this means:** the city already knows which restaurants had serious problems. It even has a plan to visit them sooner. But in most cases, the next initial inspection did not come within a year.

Finding a problem is only useful if the city can act on it.

## 3. The Fire Department already uses a risk list

So how can the city decide which places to visit first when it cannot inspect everyone?

One answer is **risk-based inspection**: use the data to find the places with a higher risk, and visit them first.

This is not a new idea for New York City.

By law, New York City must publish a list of the computer tools that help its offices make decisions. One of these tools belongs to the Fire Department.

The Fire Department also has too many buildings to inspect. Since November 2019, it has used a machine learning tool called ALARM. The tool gives every building a risk score from 1 (highest risk) to 9 (lowest risk). These scores are used to schedule building inspections. One of its data sources is 311, and we use 311 data too.

![Text from the city's report: the scores are used to schedule building inspections](images/why_5_fire_department_tool.png)

*Source: [New York City report on algorithmic tools 2025, page 63 (page 68 in the PDF)](https://www.nyc.gov/assets/oti/downloads/pdf/reports/LL35%20Report%202025%20-%20Final%20-%202026-03-27.pdf)*

This idea also gave good results for food safety.

In 2014, Chicago tested a machine learning model on two months of past inspections. The question was: how many of the places with critical violations are found in the first half of the visits? The normal order found 55% of them. The model's order found 69% of them.

*Source: [City of Chicago, Food Inspection Forecasting](https://chicago.github.io/food-inspections-evaluation)*

**What this means:** risk-based inspection is not only a theory. New York already uses it for fire safety, and Chicago tested it for restaurants with good results.

The question is no longer whether this idea is possible. The question is whether it can work for restaurant inspections in New York.

## 4. The gap

We searched the same city list to see if the city already has a tool for restaurant inspections.

We found one tool about restaurants. It reads online reviews to find reports of people who got sick from restaurant food. But this means that it helps **after** people get sick.

We found no tool in that list that helps to choose which restaurants to inspect **before** people get sick.

**That is the gap that KitchenRadar aims to fill.**

![KitchenRadar helps to choose the visit before people get sick. The city's review tool finds people after they get sick](images/why_6_the_gap.png)

*Source: [New York City report on algorithmic tools 2025, page 33 (page 38 in the PDF)](https://www.nyc.gov/assets/oti/downloads/pdf/reports/LL35%20Report%202025%20-%20Final%20-%202026-03-27.pdf)*

## 5. What we plan to build

We plan to build an **end-to-end data system** with three parts:

1. **A data pipeline.** Every week, it collects new data from two public sources: the city's restaurant inspections and the food complaints from 311.
2. **A machine learning model.** It predicts the probability that a restaurant gets a score of 28 or more at its next initial inspection. This is a **binary classification** problem: the answer is yes or no.
3. **A ranked list.** Every Monday, the restaurants with the highest probability are at the top. The inspectors can start with the first 300.

![Two data sources, a data pipeline, a model and a ranked list](images/why_7_what_we_build.png)

Behind these three parts, there is a full data platform. This is the **planned architecture**:

![KitchenRadar planned architecture: two APIs, Python, Azure Data Lake Storage, a SQL warehouse and dbt, scikit-learn and MLflow, and Looker Studio, orchestrated by Airflow](images/architecture.png)

- **Apache Airflow** runs every step automatically, every Sunday night.
- **Azure Data Lake Storage** keeps the raw data, and it is never changed.
- **A SQL warehouse and dbt** clean the data, keep its history (SCD Type 2) and build a **star schema**.
- **scikit-learn and MLflow** train the models and record every experiment.
- **Looker Studio** shows the weekly list on a dashboard.

**Why 300?** In our data profiling, we counted the initial inspections in each of the last 52 weeks. The median was 306.5. So the city can do about 300 initial inspections in a week. This is its **capacity**, and we call this number K. We chose **K = 300**.

*Source: our own result, [notebook 1](../notebooks/01_profile_inspections.ipynb), section 5.2*

**How do we measure success?** Our main metric is **Recall@K**, with K = 300. It answers one question: of all the restaurants that got a bad score, what percentage was in our top 300?

We compare our model with two baselines: a **random baseline** and the **previous-score rule** (the highest previous score first). The model is useful only if its Recall@300 is higher than both. We test it first on past inspections (**backtesting**), and then on new inspections (**live predictions**). The details are in the [README](../README.md).

The goal is not to predict every food safety problem or to replace human inspectors. It is to help the city make a better decision about who to inspect next.

When inspectors cannot visit every restaurant, every visit matters.
