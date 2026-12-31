# Data dictionary: NYC 311 food complaints

In New York City, people can call **311** to report a problem that is not an emergency, such as noise, garbage or an unsafe restaurant. These reports are public. This page explains the **food complaints** in that data, and how KitchenRadar uses them.

- **Dataset:** [311 Service Requests from 2020 to Present](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9)
- **Published by:** NYC 311, part of the Office of Technology and Innovation
- **Updated:** every day, but one day late. On Thursday morning, you can see the data up to Tuesday and early Wednesday
- **API endpoint:** `https://data.cityofnewyork.us/resource/erm2-nwe9.json`

**Why we need this data:** an inspector visits a restaurant only a few times, but customers are there every day. A complaint can be a warning sign between two inspections.

*Source: city documents, [dataset page](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9) and [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) (Excel file).*

**How to read this page:** each section starts with the facts from the **city documents**, with a link after each fact. After the facts, there is sometimes a short **example**. The people and restaurants in the examples are not real. Some things are not in any document. We checked these in our [311 notebook](../notebooks/02_profile_311.ipynb), and we write "our own check" next to them.


## 1. What happens to a complaint

1. **A person reports a problem to 311.** The city calls each report a **service request**. In this page, we call it a **complaint**. (Source: [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx))
2. **311 sends it to the responsible office.** For `Food Establishment` and `Food Poisoning`, this is the Department of Health and Mental Hygiene (DOHMH), the same office that does the restaurant inspections. (Source: [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx), sheet "All Agencies Complaint<>Details")
3. **The Health Department decides what to do.** It "will issue violations or warnings when appropriate". (Source: [Food Safety Complaint](https://portal.311.nyc.gov/article/?kanumber=KA-01111))
4. **An inspector does not always come.** For food poisoning, the city says: "While all reports are investigated, not every food establishment will be inspected prior to its next scheduled inspection." (Source: [Food Poisoning](https://portal.311.nyc.gov/article/?kanumber=KA-02051))
5. **The office closes the complaint.** `closed_date` is "The date and time that an Agency closes a Service Request". (Source: [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx))

**Closed** means that the city finished its work on the complaint. It does not have to mean that the problem is gone. This is our own reading of point 5.

### The answers of the Health Department

The column `resolution_description` "describes the last action taken on the SR by the responding agency" (source: [dataset page](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9)). *SR* means service request. These are some of the messages in the data:

| What the Health Department did | Its message, in short |
|---|---|
| Sent a warning letter | "has sent official written notification to the Owner/Landlord warning them of potential violations" |
| Waits for the regular inspection | "the reported incident is isolated. The establishment will be inspected according to its normal schedule" |
| Investigated and found violations | "Violations were issued and fines may be levied as appropriate" |
| Investigated and found nothing | "has investigated the complaint and no violations were cited" |
| The place belongs to another office | "This establishment is outside of our jurisdiction" |
| Already had a complaint about the same place | "received an earlier complaint about the same location" |

**Repeated reports, checked in profiling:** people often report the same place more than once. The city closed 86,407 of the 372,417 complaints of our four types (23.2%) because it already had one for the same place. 86,057 of them are `Rodent` and 350 are `Food Poisoning`. `Food Establishment` and `Mobile Food Vendor` do not have this message. We keep these complaints, because many reports about one place can be a warning sign. We do not know if the reports come from different people. (Source: our own check, [311 notebook](../notebooks/02_profile_311.ipynb), section 3.4)

**We do not use these messages in the model.** The city writes them after the complaint, so they can tell the model something that we did not know at that time (**data leakage**).

### Example

| Date | What happens | In the data |
|---|---|---|
| 3 May | Sam sees a mouse at Taco Shop and tells 311 | A new row, with `created_date` |
| May | The Health Department sends a warning letter to the owner | `status` is In Progress |
| 2 July | The Health Department closes the complaint | `status` is Closed, and `closed_date` is filled |
| 12 August | An inspector comes for the regular visit and finds mice | A new row in the **inspections** data |

### Why KitchenRadar uses this data

In the example, the complaint came three months before the bad inspection. Our idea is that a complaint can be an early warning. This is a **hypothesis**, not a fact. We will test it with the data.

## 2. What one row means

**One row is one complaint.** This is the **grain** of the table. The city says that each row is a service request, and that "Each row of data has a different Unique Key". (Source: [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx))

**There is no restaurant name in the table.** It has only the address of the place. Section 4 explains how we solve this.

**Checked in profiling:** `unique_key` is different in every row (372,417 rows and 372,417 different keys). So it is the **primary key** of this table. (Source: our own check, [311 notebook](../notebooks/02_profile_311.ipynb), section 3.1)

### Example

| `unique_key` | Created | Type | Detail | Address | Status |
|---|---|---|---|---|---|
| 1001 | 3 May 2026 | Food Establishment | Rodents/Insects/Garbage | 120 Main Street | Closed |
| 1002 | 9 May 2026 | Food Poisoning | 1 or 2 | 120 Main Street | Closed |
| 1003 | 20 May 2026 | Food Establishment | Food Temperature | 45 Lake Avenue | In Progress |

## 3. The columns we use

The table has 44 columns, because 311 is used for every kind of problem in the city. These are the important ones for food complaints. The end of this section lists the others.

### The complaint

| Column | What it tells you | Example |
|---|---|---|
| `unique_key` | The ID of the complaint | `67009606` |
| `created_date` | When the customer sent the complaint | `2026-05-03T13:20:00` |
| `complaint_type` | The main topic | `Food Establishment` |
| `descriptor` | More detail about the topic | `Rodents/Insects/Garbage` |
| `descriptor_2` | A third level of detail. It is not always there. Sometimes the city writes the text `N/A`, and we change it to empty | `Rodent Infestation` |
| `location_type` | The type of place | `Restaurant/Bar/Deli/Bakery` |
| `open_data_channel_type` | How the customer sent it: `PHONE`, `ONLINE` or `MOBILE` | `ONLINE` |

Three of these columns have a different name on the website:

| Name on the website | Name in the API (we use this one) |
|---|---|
| Problem (formerly Complaint Type) | `complaint_type` |
| Problem Detail (formerly Descriptor) | `descriptor` |
| Additional Details | `descriptor_2` |

In December 2025, the city changed the names on the website only. It kept the API names the same, so programs that already use the API do not break.

*Sources: the meaning of the columns is from a city document, [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) (Excel file). The two names of a column are from a city document, [311 dataset updates](https://opendata.cityofnewyork.us/311-service-requests-from-2010-to-present-updates/), which says "This does not affect API access, as the names on the backend remain the same". The example values of `complaint_type`, `descriptor` and `location_type` are in the same Excel file, sheet "All Agencies Complaint<>Details".*

### The place

| Column | What it tells you | Example |
|---|---|---|
| `bbl` | The ID of the piece of land (Borough, Block and Lot). It has 10 digits. **We use it to join with the inspections data** | `4002780001` |
| `address_type` | The kind of place that the person gave. The city lists the values Address, Block face, Intersection, LatLong and Placename | `ADDRESS` |
| `incident_address` | The address | `120 MAIN STREET` |
| `incident_zip` | The zip code | `11101` |
| `borough` | The borough | `QUEENS` |
| `latitude`, `longitude` | The position on a map | `40.7448`, `-73.9350` |

*Source: city document, [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) (Excel file).*

### The answer from the city

| Column | What it tells you | Example |
|---|---|---|
| `status` | Is the city still working on it? A few complaints have the value `Unspecified` | `In Progress` or `Closed` |
| `closed_date` | When the complaint was closed. It is empty if the complaint is still open | `2026-07-02T18:05:13` |
| `resolution_description` | The message from the city about the complaint | `The NYC Health Department has responded...` |
| `:updated_at` | When the row was last updated on the website. You only get this column if you ask for it in the API request | `2026-07-03T02:54:36` |

**The dates do not all use the same time zone.** `:updated_at` is in UTC, the standard time of the world. The other dates have no time zone. The documentation says that "you can usually assume they're in the timezone of the publisher", so we assume New York time. The **silver layer**, the part of our pipeline that cleans the data, changes `:updated_at` to New York time too. There, the column is called `updated_at`.

*Sources: city documents, [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) (Excel file), and the documentation of the website, [System Fields](https://dev.socrata.com/docs/system-fields.html) for `:updated_at` and [Floating timestamps](https://dev.socrata.com/docs/datatypes/floating_timestamp.html) for the other dates.*

### Which types of complaints are close to our topic?

311 has complaints about everything, from noise to parking. The city has a list of all the types. The Health Department has 45 types on this list, and four of them look close to our topic:

| `complaint_type` | What it is about | How close is it? | Do we use it? |
|---|---|---|---|
| `Food Establishment` | A problem at a place that serves food, such as rodents, spoiled food or a wrong food temperature | Directly relevant | Yes |
| `Food Poisoning` | People who became sick from food. The `descriptor` is the number of sick people: `1 or 2`, or `3 or More` | Directly relevant | Yes |
| `Mobile Food Vendor` | A problem at a food cart, stand or truck | Close | No |
| `Rodent` | Rats and mice in any kind of building or street | Close | No |

**Why do we not use the last two?** We checked them in the [311 notebook](../notebooks/02_profile_311.ipynb) (section 5.3):

- **`Mobile Food Vendor`:** these complaints are about food carts, but only 3 of the 30,556 restaurants with a complete `bbl` have "food cart" or "food truck" in their name. The city also says that the inspections data is about "restaurants and college cafeterias". If a cart stands in front of a restaurant, its complaint can have the `bbl` of the restaurant, and we blame the wrong place.
- **`Rodent`:** only 9.1% of these complaints have the same `bbl` as a restaurant. A rat inside a restaurant is already in `Food Establishment`: 9,144 complaints that reach a restaurant have the detail `Rodent Infestation`.

**What is inside `Rodents/Insects/Garbage`?** This is one of the problems (`descriptor`) of `Food Establishment`. It has four details (`descriptor_2`): `Rodent Infestation`, `Insect Infestation`, `Garbage Improperly Stored` and `Condition Attracting Vermin`.

**Which places do we use?** 90.0% of the `Food Establishment` complaints and 77.7% of the `Food Poisoning` complaints have the `location_type` `Restaurant/Bar/Deli/Bakery`. We use only this place. The second most common one, `Other (Explain Below)`, does not say what the place is. (Source: our own check, [311 notebook](../notebooks/02_profile_311.ipynb), section 4.2)

*Sources:*

- *The list of types, and the values of `descriptor` and `descriptor_2`: city document, [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) (Excel file), sheet "All Agencies Complaint<>Details".*
- *`Food Establishment`: city document, [Food Safety Complaint](https://portal.311.nyc.gov/article/?kanumber=KA-01111).*
- *`Food Poisoning`: city document, [Food Poisoning](https://portal.311.nyc.gov/article/?kanumber=KA-02051).*
- *`Mobile Food Vendor`: city document, [Food Safety Complaint](https://portal.311.nyc.gov/article/?kanumber=KA-01111). It sends people to a different page "to report a problem with food carts including Green Carts, stands, or trucks".*
- *`Rodent`: city document, [Rat or Mouse Complaint](https://portal.311.nyc.gov/article/?kanumber=KA-01107).*
- *"Restaurants and college cafeterias": city document, the description on the [inspections dataset page](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j).*
- *"Directly relevant" and "close" are our own opinion.*

### The columns we do not need

The first three groups are only for other kinds of problems.

| Columns | What the city says about them | Do we need them? |
|---|---|---|
| `vehicle_type`, `taxi_company_borough`, `taxi_pick_up_location` | "If the incident is identified as a taxi" | No. They are about taxis |
| `bridge_highway_name`, `bridge_highway_direction`, `road_ramp`, `bridge_highway_segment` | "If the incident is identified as a Bridge/Highway" | No. They are about bridges and highways |
| `park_facility_name`, `park_borough` | "If the incident location is a Parks Dept facility" | No. They are about parks |
| `facility_type` | "the type of city facility associated to the SR" | No. It has only empty cells and the text `N/A` in our four types (checked in profiling) |
| `due_date` | "Date when responding agency is expected to update the SR" | No. It is empty in all rows of our four types (checked in profiling) |
| `agency`, `agency_name` | The "responding City Government Agency" | No. The city lists our types under the Health Department |
| `resolution_action_updated_date` | "Date when responding agency last updated the SR" | No. We use `:updated_at` to find the changes |
| `cross_street_1`, `cross_street_2`, `intersection_street_1`, `intersection_street_2`, `street_name`, `city`, `landmark`, `location`, `x_coordinate_state_plane`, `y_coordinate_state_plane` | The place of the complaint, in other forms | No. We use the `bbl` to find the restaurant |
| `community_board`, `council_district`, `police_precinct` | The area of the complaint | Not now. The inspections data already has the borough of each restaurant |
| `:id` | The ID that the website gives to the row. You only get it if you ask for it | No. Our primary key is `unique_key` |

*SR* means service request, the city's name for a complaint.

We still save **all** columns in the raw files and in bronze. Silver leaves these columns out. If we need one of them later, it is there.

*Sources: the words in quotes are from a city document, the column descriptions on the [dataset page](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9). The same columns are explained in the [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) (Excel file). The last column of the table is our own plan.*

## 4. How we connect a complaint to a restaurant

- **Both datasets have a `bbl`.** So we can **join** them on this column. (Sources: [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) and [inspections dataset page](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j))
- **A `bbl` is a place, not a restaurant.** The city calls it a "Parcel number that identifies the location of the building or property". (Source: [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx))
- **So one `bbl` can have more than one restaurant.** When this happens, the data does not tell us which restaurant the complaint is about.

### What we found about the `bbl`

| Question | Result | What we do |
|---|---|---|
| Is the `bbl` missing? | It is empty in 20,710 complaints (5.6%) | We do not fill it. The complaints stay in the silver layer, but we cannot connect them to a restaurant. So they are left out when we join the two tables |
| Is the format right? | All the other values have 10 digits, but 47 of them are `0000000000`. This is a **sentinel value**: it looks filled, but it means "missing" | The silver layer changes it to empty |
| Is it the right place? | The first digit of the `bbl` and the column `borough` agree in 99.92% of the complaints. The biggest groups that differ are Marble Hill and Rikers Island. By law, they belong to another borough than people think | We trust the `bbl` more than `borough` |

**Why is the `bbl` missing?** It depends on `address_type`. A street corner is not on one piece of land, so it has no `bbl`.

| `address_type` | Complaints without a `bbl` |
|---|---|
| `INTERSECTION` (a street corner) | 99.3% |
| `BLOCKFACE` (one side of a street) | 98.3% |
| `ADDRESS` | 1.7% |

**Which types lose the most?**

| `complaint_type` | Without a `bbl`, or with only zeros |
|---|---|
| `Food Establishment` | 3.8% |
| `Rodent` | 4.1% |
| `Food Poisoning` | 6.2% |
| `Mobile Food Vendor` | 23.9%, because many food carts stand at a street corner |

*Sources: our own checks, [311 notebook](../notebooks/02_profile_311.ipynb), sections 3.2, 3.3 and 3.5. The values of `address_type` are from a city document, [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) (Excel file). Marble Hill and Rikers Island: [Geosupport guide](https://glokatz.github.io/upg-draft/chapters/chapterV/section07), NYC Department of City Planning.*

### What we found when we joined the two tables

| Question | Result |
|---|---|
| How many complaints reach a restaurant? | 65,723 of the 82,434 food complaints about a restaurant (79.7%) |
| How many restaurants have a complaint? | 22,945 of the 30,556 restaurants with a complete `bbl` (75.1%) have at least one since 2020 |
| How many restaurants share a `bbl`? | 16,257 restaurants (53.2%) are alone. The others share a `bbl` |
| Which `bbl` has the most restaurants? | Bryant Park in Manhattan, with 127 |

**Why do some complaints reach nobody?** One reason is that closed restaurants are not in the inspections data: "Restaurants that go out of business are removed" ([About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx)). There may be other reasons that we do not know.

*Source: our own checks, [311 notebook](../notebooks/02_profile_311.ipynb), sections 5.1 and 5.2.*

### Our plan

We share the complaints equally between the restaurants at the same `bbl`. We also keep the number of restaurants at the `bbl` as its own column, so the model knows when the information is weak. This is our own decision. When we have a model, we will compare it with other rules and keep the best one (**model selection**).

### Example

Taco Shop, Pizza Place and New Cafe share one address. The address gets 6 complaints.

> 6 complaints ÷ 3 restaurants = **2 complaints for each restaurant**

If we give all 6 complaints to each restaurant, we count every complaint three times. A clean restaurant then looks bad because of its neighbour.

## 5. Old complaints change

A complaint is not finished when it is created. The city updates the **same row** later, for example when it closes the complaint. It says that "expected values for many fields will change over time". (Source: [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx))

### Example

We download the same complaint two times:

| We download it in | `status` | `closed_date` | `resolution_description` |
|---|---|---|---|
| May | In Progress | *(empty)* | "has sent official written notification to the Owner..." |
| July | Closed | 2 July | "has responded to your service request..." |

In July, the first message is gone. The new message replaced it.

### What this means for us

1. **Downloading a complaint one time is not enough.** We must come back for the changes.
2. **We must keep our old copies.** If we did not save the row in May, we cannot see that the city sent a warning letter.

**Still open:** which columns change when a complaint is closed? We can answer this when the pipeline has saved the same complaint two times.

## 6. How we download the data every week

We need fresh data every week. There are two ways to get it:

| Way | What we download | When it is a good choice |
|---|---|---|
| **Full snapshot** | The whole table again | The table is small, or we cannot see which rows changed |
| **Incremental load** | Only the rows that are new or changed since last week | The table is large, and we can see which rows changed |

**How can we see which rows changed?** Every row has a column called `:updated_at`. It shows when the row was last updated. (Source: [System Fields](https://dev.socrata.com/docs/system-fields.html))

### Our plan

- **311: incremental load.** Only a small part of the rows changes in a week, so we do not need to download the others again.
- **Inspections: full snapshot.** The city writes all the rows again each time. Then every row has a new `:updated_at`, and we cannot see which rows really changed. (Source: our own check, [inspections notebook](../notebooks/01_profile_inspections.ipynb), section 6)

### Can we trust `:updated_at` in the 311 data?

| Question | Result |
|---|---|
| Does it change for all the rows every day? | No. In the last 7 days of our file, only 1.9% of the rows were updated |
| Does it miss a change? | We found no missed change. All 47,918 complaints that were closed after 26 December 2025 have an `:updated_at` after the closing time |

On one day, 26 December 2025, 304,152 of the 372,417 rows were updated together. It was probably one big rewrite of the table, and we do not know the reason. If this happens again, the download of that week is much bigger, but the data is still correct.

*Source: our own checks, [311 notebook](../notebooks/02_profile_311.ipynb), section 4.3.*

### Example of an incremental load

On Sunday 3 May, we download the complaints. The newest `:updated_at` in our saved files is **2 May**. This is called the **watermark**: it marks how far we have the data.

On Sunday 10 May, we ask 311 only for the rows that were updated **after 2 May**:

| Complaint | Created | `:updated_at` | Do we download it on 10 May? |
|---|---|---|---|
| 2001 | 20 April | 21 April | No. Nothing changed, and we already have it |
| 2002 | 20 April | 7 May | Yes. It is an old complaint, but it changed |
| 2003 | 6 May | 6 May | Yes. It is a new complaint |

Then we move the watermark to 7 May, and we do the same next Sunday.

### Rows that arrive late

A row can appear in the table later than its `:updated_at` says. So we go back 3 more days, and ask for everything since 29 April. This is called a **lookback window**. We may get some rows a second time. That is not a problem, because the silver layer keeps only the newest version of each complaint. This is called **deduplication**, and [this page](data_layers.md#the-complaints-keep-only-the-newest-version) shows how it works.

**Are 3 days enough?** We compared our file of 23 December 2026 with the full file of 27 December. 96,775 complaints had not changed since 23 December, so the old file had to have all of them. **0 were missing or older.** This is only one comparison, so we check it again with the next full download.

*Source: our own check, [check_late_rows.py](../scripts/check_late_rows.py).*

### Rows that the city deletes

A deleted complaint just disappears from the table. A weekly file cannot show this, because a complaint without a change is not in the weekly file either. Only a full download can show it.

**Our decision:** after each weekly download, we compare our number of different complaints with the city's number. If they are different, we download everything again. This is called a **full refresh**. One deleted and one missed complaint can hide each other, because then the two numbers are equal. So we also do a full refresh every 28 days.

This plan is our own decision. The code is in [extract_complaints.py](../scripts/extract_complaints.py).

## 7. Mistakes to avoid

| Do not think that... | Because... | What we do |
|---|---|---|
| **...a complaint is a proof** | It is what one person says. Nobody checked it yet | We use it as a warning sign, not as a fact |
| **..."Closed" means that the problem was real, or that it is fixed** | It only means that the city finished its work | We do not use "Closed" as a result |
| **...more complaints always means a dirtier restaurant** | A place with 1,000 customers a day can get more complaints than a small one, even if it is cleaner | We remember this when we read the results |
| **...every complaint is about a restaurant** | Some are about food carts, school cafeterias or street fairs | In profiling, 90.0% of `Food Establishment` and 77.7% of `Food Poisoning` have the `location_type` `Restaurant/Bar/Deli/Bakery`. We use only these, and only if we can join them to a restaurant |
| **...every complaint has a `bbl`** | 20,710 of the 372,417 complaints (5.6%) have no `bbl`, and 47 more have only zeros | We cannot connect them to a restaurant, so they are left out when we join the two tables. Silver still has them. Section 4 explains why the `bbl` is missing |
| **...we can use all the complaints for a prediction** | On 12 August, we do not know the complaints of 20 August. If the model uses them, it sees the future. This is called **data leakage** | We use only the complaints from **before** the inspection |

*Sources:*

- *A complaint is not a proof: city document, [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx). It says that the data "represents complaints about the city, as opposed to objective snapshots of city services".*
- *Closed: city document, [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx). `closed_date` is "The date and time that an Agency closes a Service Request".*
- *Food carts, school cafeterias and street fairs: city document, [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx), sheet "All Agencies Complaint<>Details".*
- *The other rows, and the last column, are our own reasoning.*

## 8. How the two datasets work together

The inspections data tells us **what the inspector found**. The 311 data tells us **what customers saw between two inspections**.

| | Inspections | 311 food complaints |
|---|---|---|
| Who creates the data? | An inspector | Any person |
| One row is | One violation at one inspection | One complaint |
| What do we use it for? | The label, and the history of the restaurant | A warning sign |

### Example

We want to predict the inspection of Taco Shop on 12 August. This is what we know **before** that day:

| From | What we know |
|---|---|
| Inspections | The last score was 30 |
| 311 | There were 2 complaints since the last inspection |

The model uses both facts to estimate the risk.

*Source: a summary of the sections above and of our [inspections data dictionary](data_dictionary_inspections.md).*

## 9. How to load the data

**1. Ask only for the types we need.** The full table is very large. For the profiling, we used the four types from section 3:

```
complaint_type in ('Food Establishment', 'Food Poisoning', 'Mobile Food Vendor', 'Rodent')
```

The pipeline needs only two of them:

```
complaint_type in ('Food Establishment', 'Food Poisoning')
```

These two types have 97,638 complaints since 2020 (file of 23 December 2026), so we load all the years. (Source: our own check, [311 notebook](../notebooks/02_profile_311.ipynb), section 6)

We filter only the type in the download. The place and the `bbl` come later: the silver layer cleans them, and the gold layer uses only the complaints about restaurants.

**2. Read the codes as text.** `unique_key`, `bbl` and `incident_zip` look like numbers, but they are codes. We never add them or calculate with them.

## 10. All city documents in one place

We read all of them in December 2026.

| Source | What we used it for |
|---|---|
| [Dataset page on NYC Open Data](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9) | The description and the columns |
| [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) (Excel file), NYC Open Data, updated in 2025 | The grain, the columns, the update time and the limits |
| [311 dataset updates](https://opendata.cityofnewyork.us/311-service-requests-from-2010-to-present-updates/), NYC Open Data, December 2025 | The new column names |
| [Food Safety Complaint](https://portal.311.nyc.gov/article/?kanumber=KA-01111), NYC311 | What people can report |
| [Food Poisoning](https://portal.311.nyc.gov/article/?kanumber=KA-02051), NYC311 | What happens after a report |
| [Rat or Mouse Complaint](https://portal.311.nyc.gov/article/?kanumber=KA-01107), NYC311 | The `Rodent` type |
| [About Restaurant Inspection Data](https://data.cityofnewyork.us/api/views/43nn-pn8j/files/0658bb14-1b0a-4fc6-b389-d42ae6e9d3be?download=true&filename=About_NYC_Restaurant_Inspection_Data_on_NYC_OpenData_050222.docx), NYC Health Department | Closed restaurants are removed |
| [System Fields](https://dev.socrata.com/docs/system-fields.html), Socrata | `:updated_at` |
| [Floating timestamps](https://dev.socrata.com/docs/datatypes/floating_timestamp.html), Socrata | The time zone of the other dates |
| [Geosupport guide](https://glokatz.github.io/upg-draft/chapters/chapterV/section07), NYC Department of City Planning | Marble Hill and Rikers Island |
