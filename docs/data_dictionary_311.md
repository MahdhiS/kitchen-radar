# Data dictionary: NYC 311 food complaints
 
In New York City, people can call **311** to report a problem that is not an emergency, such as noise, garbage or an unsafe restaurant. These reports are public. This page explains the **food complaints** in that data, and how KitchenRadar uses them.
 
- **Dataset:** [311 Service Requests from 2020 to Present](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9)
- **Published by:** NYC 311, part of the Office of Technology and Innovation
- **Updated:** every day, but one day late. On Thursday morning, you can see the data up to Tuesday and early Wednesday
- **API endpoint:** `https://data.cityofnewyork.us/resource/erm2-nwe9.json`
 
**Why we need this data:** an inspector visits a restaurant only a few times, but customers are there every day. A complaint can be a warning sign between two inspections.
 
*Source: city documents, [dataset page](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9) and [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) (Excel file).*
 
**How to read this page:** each section starts with the facts from the **city documents**, with a link after each fact. After the facts, there is sometimes a short **example**. The people and restaurants in the examples are not real. Some things are not in any document. For these, we write **to be checked in profiling**. We will check them in our notebook first, and then write the answer and the reason here.
 
 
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
 
**To be checked in profiling:** are there other messages, how often does each one appear, and at which `status`?
 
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
 
**To be checked in profiling:** is `unique_key` really different in every row?
 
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
| `descriptor_2` | A third level of detail. It is not always there | `Rodent Infestation` |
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
| `incident_address` | The address | `120 MAIN STREET` |
| `incident_zip` | The zip code | `11101` |
| `borough` | The borough | `QUEENS` |
| `latitude`, `longitude` | The position on a map | `40.7448`, `-73.9350` |
 
*Source: city document, [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) (Excel file).*
 
### The answer from the city
 
| Column | What it tells you | Example |
|---|---|---|
| `status` | Is the city still working on it? | `In Progress` or `Closed` |
| `closed_date` | When the complaint was closed. It is empty if the complaint is still open | `2026-07-02T18:05:13` |
| `resolution_description` | The message from the city about the complaint | `The NYC Health Department has responded...` |
| `:updated_at` | When the row was last updated on the website. You only get this column if you ask for it in the API request | `2026-07-03T02:54:36` |
 
*Sources: city documents, [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) (Excel file), and [System Fields](https://dev.socrata.com/docs/system-fields.html) for `:updated_at`.*
 
### Which types of complaints are close to our topic?
 
311 has complaints about everything, from noise to parking. The city has a list of all the types. The Health Department has 45 types on this list, and four of them look close to our topic:
 
| `complaint_type` | What it is about | How close is it? | Do we use it? |
|---|---|---|---|
| `Food Establishment` | A problem at a place that serves food, such as rodents, spoiled food or a wrong food temperature | Directly relevant | Yes |
| `Food Poisoning` | People who became sick from food. The `descriptor` is the number of sick people: `1 or 2`, or `3 or More` | Directly relevant | Yes |
| `Mobile Food Vendor` | A problem at a food cart, stand or truck | Close | To be checked in profiling |
| `Rodent` | Rats and mice in any kind of building or street | Close | To be checked in profiling |
 
What we will check for the last two:
 
- **`Mobile Food Vendor`:** are there food trucks or food carts in the inspections data? The city says that the inspections data is about "restaurants and college cafeterias". We will check if this is true.
- **`Rodent`:** how many of these complaints are at the same `bbl` as a restaurant?
 
We will write the decision and the reason here after the profiling.
 
*Sources:*
 
- *The list of types, and the examples of `descriptor`: city document, [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) (Excel file), sheet "All Agencies Complaint<>Details".*
- *`Food Establishment`: city document, [Food Safety Complaint](https://portal.311.nyc.gov/article/?kanumber=KA-01111).*
- *`Food Poisoning`: city document, [Food Poisoning](https://portal.311.nyc.gov/article/?kanumber=KA-02051).*
- *`Mobile Food Vendor`: city document, [Food Safety Complaint](https://portal.311.nyc.gov/article/?kanumber=KA-01111). It sends people to a different page "to report a problem with food carts including Green Carts, stands, or trucks".*
- *`Rodent`: city document, [Rat or Mouse Complaint](https://portal.311.nyc.gov/article/?kanumber=KA-01107).*
- *"Restaurants and college cafeterias": city document, the description on the [inspections dataset page](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j).*
- *"Directly relevant" and "close" are our own opinion.*
 
### The columns we probably do not need
 
The first three groups are only for other kinds of problems. For the other groups, we need to look at the data first.
 
| Columns | What the city says about them | Do we need them? |
|---|---|---|
| `vehicle_type`, `taxi_company_borough`, `taxi_pick_up_location` | "If the incident is identified as a taxi" | No. They are about taxis |
| `bridge_highway_name`, `bridge_highway_direction`, `road_ramp`, `bridge_highway_segment` | "If the incident is identified as a Bridge/Highway" | No. They are about bridges and highways |
| `park_facility_name`, `park_borough` | "If the incident location is a Parks Dept facility" | No. They are about parks |
| `facility_type` | "the type of city facility associated to the SR" | To be checked in profiling: how many rows have a value? |
| `due_date` | "Date when responding agency is expected to update the SR" | To be checked in profiling: how many rows have a value? |
| `agency`, `agency_name` | The "responding City Government Agency" | To be checked in profiling: which values do they have? |
| `resolution_action_updated_date` | "Date when responding agency last updated the SR" | To be checked in profiling: how is it different from `:updated_at`? |
| `cross_street_1`, `cross_street_2`, `intersection_street_1`, `intersection_street_2`, `street_name`, `city`, `landmark`, `address_type`, `location`, `x_coordinate_state_plane`, `y_coordinate_state_plane` | The place of the complaint, in other forms | To be checked in profiling: are `bbl` and `incident_address` enough? |
| `community_board`, `council_district`, `police_precinct` | The area of the complaint | To be checked in profiling: do we need the area? |
 
*SR* means service request, the city's name for a complaint.
 
We still save **all** columns in the raw layer. If we need one of them later, it is there.
 
*Sources: the words in quotes are from a city document, the column descriptions on the [dataset page](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9). The same columns are explained in the [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) (Excel file). The last column of the table is our own plan.*
 
## 4. How we connect a complaint to a restaurant
 
- **Both datasets have a `bbl`.** So we can **join** them on this column. (Sources: [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx) and [inspections dataset page](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j))
- **A `bbl` is a place, not a restaurant.** The city calls it a "Parcel number that identifies the location of the building or property". (Source: [311 data dictionary](https://data.cityofnewyork.us/api/views/erm2-nwe9/files/c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d?download=true&filename=311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx))
- **So one `bbl` can have more than one restaurant.** When this happens, the data does not tell us which restaurant the complaint is about.
 
**To be checked in profiling:** how many restaurants share their `bbl` with another restaurant?
 
### Our plan
 
We share the complaints equally between the restaurants at the same `bbl`. We also keep the number of restaurants at the `bbl` as its own column, so the model knows when the information is weak. This is our own decision, and we will test it when we build the features.
 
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
 
**To be checked in profiling:** which columns change when a complaint is closed? To see this, we must save the same complaint two times.
 
## 6. How we download the data every week
 
We need fresh data every week. There are two ways to get it:
 
| Way | What we download | When it is a good choice |
|---|---|---|
| **Full snapshot** | The whole table again | The table is small, or we cannot see which rows changed |
| **Incremental load** | Only the rows that are new or changed since last week | The table is large, and we can see which rows changed |
 
**How can we see which rows changed?** Every row has a column called `:updated_at`. It shows when the row was last updated. (Source: [System Fields](https://dev.socrata.com/docs/system-fields.html))
 
### Our plan
 
- **311: incremental load.** The table is very large, because it has every kind of complaint since 2020. We expect that `:updated_at` changes only when that complaint changes.
- **Inspections: full snapshot.** The table is much smaller. We expect that the city writes all the rows again on the same day. Then every row has a new `:updated_at`, and we cannot see which rows really changed.
 
**To be checked in profiling:** how are the `:updated_at` values spread in each dataset? The answer tells us if this plan is right.
 
### Example of an incremental load
 
On Sunday 3 May, we download the complaints. The newest `:updated_at` that we have is **2 May**. We write this date down. It is called the **watermark**: it marks how far we have the data.
 
On Sunday 10 May, we ask 311 only for the rows that were updated **after 2 May**:
 
| Complaint | Created | `:updated_at` | Do we download it on 10 May? |
|---|---|---|---|
| 2001 | 20 April | 21 April | No. Nothing changed, and we already have it |
| 2002 | 20 April | 7 May | Yes. It is an old complaint, but it changed |
| 2003 | 6 May | 6 May | Yes. It is a new complaint |
 
Then we move the watermark to 7 May, and we do the same next Sunday.
 
**One safety step:** a row can arrive late. So we go back 3 more days, and ask for everything after 29 April. We may get some rows a second time. That is not a problem, because we keep each version only once.
 
This plan is our own decision.
 
## 7. Mistakes to avoid
 
| Do not think that... | Because... | What we do |
|---|---|---|
| **...a complaint is a proof** | It is what one person says. Nobody checked it yet | We use it as a warning sign, not as a fact |
| **..."Closed" means that the problem was real, or that it is fixed** | It only means that the city finished its work | We do not use "Closed" as a result |
| **...more complaints always means a dirtier restaurant** | A place with 1,000 customers a day can get more complaints than a small one, even if it is cleaner | We remember this when we read the results |
| **...every complaint is about a restaurant** | Some are about food carts, school cafeterias or street fairs | We keep only the complaints that we can join to a restaurant |
| **...every complaint has a `bbl`** | Some may be empty. We cannot connect them to a restaurant | To be checked in profiling: how many are there? |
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
 
**1. Ask only for the types we need.** The full table is very large. For the profiling, we need only the four types from section 3. This is the filter for the API:
 
```
complaint_type in ('Food Establishment', 'Food Poisoning', 'Mobile Food Vendor', 'Rodent')
```
 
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
| [System Fields](https://dev.socrata.com/docs/system-fields.html), Socrata | `:updated_at` |
 