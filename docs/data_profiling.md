# Data profiling report

New York City cannot inspect all its restaurants on time. **KitchenRadar** will make a list every week of the restaurants that the city should visit first. It uses two public sources:

- **Restaurant inspections:** a city inspector visits a restaurant and checks if the food is safe. The inspector writes down every problem and gives the visit a score. ([dataset page](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j))
- **311 food complaints:** people can call **311** to report a problem to the city, for example a mouse in a restaurant. ([dataset page](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9))

Before we build the pipeline, we checked what the data really looks like. This step is called [data profiling](https://ibm.com/think/topics/data-profiling). This page has the results and our decisions, without code.

- **The proof:** every number comes from [notebook 1, inspections](../notebooks/01_profile_inspections.ipynb) or [notebook 2, complaints](../notebooks/02_profile_311.ipynb).
- **The columns:** the data dictionaries explain them, for the [inspections](data_dictionary_inspections.md) and the [complaints](data_dictionary_311.md).
- **The problems:** the [data quality issue log](data_issues.md) lists all of them.
- **The date:** we saved the data in December 2026. The city updates it every day, so a new download gives slightly different numbers.

*[CRISP-DM](https://s2.smu.edu/tfomby/eco5385_eco6380/data/SPSS/CRISPWP-0800%20Data%20Mining%20Standards.pdf), a standard process for data projects, has two documents for this step: a **data description report** and a **data quality report**. This page is a short version of both.*

## The city's words

You need these words to understand the results.

| Word | What it means | Source |
|---|---|---|
| **Violation** | One problem that the inspector finds, for example mice. Each violation gives points | [How We Score and Grade](https://www.nyc.gov/assets/doh/downloads/pdf/rii/how-we-score-grade.pdf) |
| **Score** | All the points of one inspection together. **A high score is bad** | [How We Score and Grade](https://www.nyc.gov/assets/doh/downloads/pdf/rii/how-we-score-grade.pdf) |
| **Inspection cycle** | One round of visits to a restaurant. After some months, a new cycle starts | [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx) |
| **Initial inspection** | The first visit of a cycle. The restaurant does not know the date | [Operating a Restaurant](https://www.nyc.gov/site/doh/business/food-operators/operating-a-restaurant.page) |
| **Re-inspection** | The second visit of the same cycle. It happens only if the first score is 14 or more | [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx) |
| **`bbl`** (borough, block and lot) | The ID of a piece of land. One piece of land can have many restaurants | [PLUTO data dictionary](https://s-media.nyc.gov/agencies/dcp/assets/files/pdf/data-tools/bytes/PLUTODD.pdf) |

In this report, a **bad inspection** is an inspection with a score of 28 or more. The city gives its worst grade, C, from 28 points ([Letter Grading](https://www.nyc.gov/site/doh/business/food-operators/letter-grading-for-restaurants.page)).

## The short answer

**Can we use the data?** Yes. We can identify every inspection and every complaint, and every inspection that we want to predict has a score.

**Can we connect the two sources?** Yes, with the `bbl`. About 80% of the food complaints about restaurants reach a restaurant in our table. But the data does not say which restaurant a complaint is about. When many restaurants have the same `bbl`, we need a rule.

## The two sources

| | Restaurant inspections | 311 food complaints |
|---|---|---|
| Source | [NYC Open Data, 43nn-pn8j](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j) | [NYC Open Data, erm2-nwe9](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9) |
| Grain (what one row means) | One violation at one inspection | One complaint |
| Size | 296,005 rows, 93,050 inspections, 31,519 restaurants | 372,417 rows in four complaint types. We use two types, with 97,638 rows |
| Key | **Composite key** of an inspection: `camis` + `inspection_date` + `inspection_type` | **Primary key**: `unique_key` |
| Period | About three years for each restaurant, only restaurants that are still active | From 2020 until now |
| How it changes | The city rewrites the whole table (**full replace**) | Only some rows change |
| How we load it | **Full snapshot** every week | **Incremental load** every week |

## What we learned

### About 1 in 6 initial inspections is bad

We want to predict the score of the **initial inspection**. For this visit, the city can choose which restaurant to visit first. The re-inspection happens anyway.

The data has 46,791 initial inspections, and 8,304 of them are bad. So the **base rate**, the share of bad inspections, is 17.7%.

The bad inspections are the smaller group. This is called [class imbalance](https://developers.google.com/machine-learning/crash-course/overfitting/imbalanced-datasets), and it makes **accuracy** a poor metric. A model that always says "not bad" has an accuracy of 82.3%, but it finds no bad restaurant.

**Our decision:** we do not use accuracy. We use [recall at K](https://developers.google.com/machine-learning/glossary/metrics). It answers this question: how many of all the bad inspections are in the first K places of our list?

*Proof: notebook 1, section 5.1.*

### The city does about 300 initial inspections in a week

**K** is the number of restaurants on our weekly list. The list must not be longer than the work that the city can do in one week. So we counted the initial inspections in each of the last 52 weeks. The median is 306.5.

**Our decision:** K is 300. Every week, the list shows the 300 restaurants with the highest risk.

*Proof: notebook 1, section 5.2.*

### Most of the worst restaurants wait more than one year

After a bad inspection, the city wants to come back soon. Its plan is to start the next cycle 3 to 5 months after the re-inspection ([About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx)).

Here is a made-up example:

| Date | What happens to Taco Shop |
|---|---|
| 1 March 2024 | Initial inspection. The score is 40, so it is bad |
| 1 April 2024 | Re-inspection. It is still the same cycle |
| July to September 2024 | **The plan:** the next initial inspection should be here |
| 1 September 2025 | **What really happens:** the next initial inspection, 18 months after the first one |

We checked how often this happens. For each bad initial inspection, we looked for the **next initial inspection** of the same restaurant. We used only inspections from January 2024 or later that are at least one year old.

- **26.2%** had the next initial inspection within one year.
- **About 74%** did not.

![After a score of 28 or more, 26.2% had the next initial inspection within one year and about 74% did not. The city's plan is 3 to 5 months after the re-inspection](images/waiting_time.png)

This result does not mean that nobody visited these restaurants for one year. In the example, an inspector came on 1 April for the re-inspection. But that visit belongs to the old cycle. We measure how long it takes until a new cycle starts.

**Why it is important:** the city cannot visit every restaurant on time, so the order of the visits is important. This is the main reason for the project.

*Proof: notebook 1, section 5.4.*

### The two tables change in different ways, so we load them differently

Our pipeline will download new data every week. Can it download only the rows that changed? Both tables have a hidden column, `:updated_at`, with the time of the last update of each row. We used it to find the answer.

| | Inspections | Complaints |
|---|---|---|
| What we found | The city rewrites the whole table. All the rows were updated within about 6 minutes | Only 1.9% of the rows were updated in the last 7 days |
| Does `:updated_at` show what changed? | No. Every row looks new | Yes. We tested 47,918 closed complaints, and it missed no change |
| **Our decision** | **Full snapshot:** we save the whole table every week, and compare it with the week before | **Incremental load:** we download only the new and changed rows |

For the complaints, `:updated_at` is our [watermark](https://learn.microsoft.com/azure/data-factory/tutorial-incremental-copy-overview): it shows where the last download stopped. Both ways are a kind of [change data capture (CDC)](https://docs.databricks.com/en/data-engineering/what-is-cdc.html), which means finding what changed in a source.

*Proof: notebook 1, section 6, and notebook 2, section 4.3.*

### Only two of the four complaint types help us

People can report many kinds of problems to 311. We checked the four types that are close to food:

| Complaint type | Do we use it? | Why |
|---|---|---|
| `Food Establishment` (a problem at a place that serves food) | Yes | 90.0% are about a restaurant, bar, deli or bakery |
| `Food Poisoning` (people became sick from food) | Yes | 77.7% are about a restaurant, bar, deli or bakery |
| `Mobile Food Vendor` (food carts and food trucks) | No | Our restaurant table has almost no food carts or food trucks |
| `Rodent` (rats and mice, anywhere in the city) | No | Only 9.1% have the same `bbl` as a restaurant. A rat inside a restaurant is already in `Food Establishment` |

**Our decision:** we use the first two types, and only when the place is `Restaurant/Bar/Deli/Bakery`. We lose some useful complaints. But if we use a complaint about the wrong place, we blame a restaurant that did nothing wrong.

*Proof: notebook 2, sections 4.2 and 5.3.*

### A complaint reaches a piece of land, not a restaurant

A complaint has no restaurant name and no restaurant ID. It has a `bbl`, and the inspections have it too. So we connect the two tables with the `bbl`. We tested this with [cross-table profiling](https://ibm.com/think/topics/data-profiling), which means checking if two tables connect correctly.

- **Most complaints reach a restaurant.** 65,723 of the 82,434 food complaints about restaurants (79.7%) have the same `bbl` as a restaurant in our table. The others are **orphaned records**, rows without a partner in the other table. We do not use them.
- **Many restaurants share a `bbl`.** 53.2% of the restaurants with a complete `bbl` are alone at their `bbl`. For them, a complaint is clear. The others share it. The biggest `bbl` is Bryant Park, a park with 127 restaurants.

When restaurants share a `bbl`, we do not know which one the complaint is about. So we need a rule. A made-up example: Taco Shop, Pizza Place and Noodle Bar have the same `bbl`, and there are 6 complaints.

| Rule | Each restaurant gets | Problem |
|---|---|---|
| Give all the complaints to each one | 6 | 6 complaints become 18 |
| Give nothing | 0 | We lose the information for about half of the restaurants |
| **Share equally (our choice)** | 2 | The numbers are only an estimate |

**Our decision:** we share the complaints equally, because the total stays correct. In data warehousing, this is called [allocation](http://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/allocated-fact). We also save how many restaurants share the `bbl`, so the model can learn when the number is less certain. When we have a model, we will test if this is the best rule.

![Made-up example: six complaints at one piece of land are shared equally between three restaurants, so each one gets two](images/complaint_sharing.png)

*Proof: notebook 2, sections 5.1 and 5.2.*

## The most important data quality issues

These are the four biggest problems. The pipeline fixes them in the **silver layer**, where we clean the data, and in the **gold layer** after it ([how the layers work](data_layers.md)). The [data quality issue log](data_issues.md) shows which problems are already fixed. The raw data never changes.

| Problem | Type | How many | What we do |
|---|---|---|---|
| A complaint has no `bbl`, or only zeros | Missing value, and [sentinel value](https://www.oreilly.com/content/handling-missing-data/) | 20,710 empty and 47 with zeros, of 372,417 | Drop the complaint, because it cannot reach a restaurant |
| A restaurant has only the first digit of the `bbl` | Invalid format | 604 of 31,519 restaurants | Change it to empty and keep the restaurant, because it can still be risky |
| The score is too low. The inspector found a **critical violation**, which gives at least 5 points, but the score is below 5 ([How We Score and Grade](https://www.nyc.gov/assets/doh/downloads/pdf/rii/how-we-score-grade.pdf)) | Conflicting values | 56 of 46,791 initial inspections | Do not use these inspections to train or test the model |
| Two rows are the same in every column | Exact duplicates | 225 of 296,005 rows | Keep one of them |

**Our rule:** we drop a row only when the part that we need is broken. The full list is in the [data quality issue log](data_issues.md).

## What this data cannot tell us

- **What happened to closed restaurants.** The city removes them from the table, so we see only restaurants that are still open. This is called [survivorship bias](https://www.scribbr.com/research-bias/survivorship-bias/).
- **The first score of old inspections.** The owner can go to a hearing and ask the city to change the score. This is called **adjudication**. The table shows only the newest score. We can save the first score only from the day when we start our own snapshots.
- **If a complaint is true.** A complaint is what one person says. We do not know if it is correct.
- **The score of a restaurant that nobody inspected.** Without an inspection, we cannot check if our prediction was right. This is called the [selective labels problem](https://pmc.ncbi.nlm.nih.gov/articles/PMC5958915).

## Questions for the next steps

We answer questions 1 to 4 in the **exploratory data analysis (EDA)**. We answer question 5 when we compare the models (**model selection**).

1. Which complaints do we count: the ones from the last year, or from the last two years?
2. Do many complaints about the same place mean a higher risk?
3. Does a long time since the last inspection mean a higher risk?
4. Some restaurants have no contract with a pest control company. Do they have more problems later?
5. Is it the best rule to share the complaints equally?
