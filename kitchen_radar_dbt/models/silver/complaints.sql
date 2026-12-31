-- Clean food complaints. One row = one complaint
-- We keep all the places here. The gold layer keeps only the restaurants

-- Which columns do we leave out? The 311 data dictionary has the full list
-- - location: it has the same values as latitude and longitude
-- - :id: this is the city's ID for the row. Our primary key is unique_key
-- - agency, agency_name: the value is always the Health Department
-- - street_name, city, landmark and other address columns: we use the bbl to find the restaurant
-- - community_board, council_district, police_precinct: we do not need the area now
-- - resolution_action_updated_date: we use closed_date and updated_at
-- - park_facility_name, park_borough: they are for complaints about parks

-- 1. Deduplication: find the newest row of each complaint
-- Why can a complaint have more than one row in bronze?
-- - The city changed it. For example, it was In Progress, and now it is Closed
-- - It is in our lookback window. We always look back 3 days, so we get some complaints again
-- How do we find the newest row?
-- - partition by: make one group for each complaint
-- - order by: put the row with the newest :updated_at first
-- - load_date: if two rows have the same time, put the row from the newer file first
-- - row_number: give the first row of each group the number 1
with numbered as (
    select
        *,
        row_number() over (
            partition by unique_key
            order by `:updated_at` desc, load_date desc
        ) as newest_first
    from {{ source('bronze', 'complaints') }}
)

-- 2. Clean the columns that we use
select
    -- The complaint
    unique_key,
    complaint_type,
    descriptor,
    nullif(descriptor_2, 'N/A') as descriptor_2,
    open_data_channel_type,

    -- The place
    nullif(location_type, 'N/A') as location_type,
    address_type,
    incident_address,
    incident_zip,
    borough,
    nullif(bbl, '0000000000') as bbl,
    try_cast(latitude as double) as latitude,
    try_cast(longitude as double) as longitude,

    -- The dates, in New York time
    try_cast(created_date as timestamp) as created_date,
    try_cast(closed_date as timestamp) as closed_date,

    -- The answer from the city
    status,
    resolution_description,

    -- When the data is from. The city sends :updated_at in UTC, so we change it to New York time
    from_utc_timestamp(try_cast(`:updated_at` as timestamp), 'America/New_York') as updated_at,
    load_date

from numbered

-- 3. Keep only the newest row of each complaint
where newest_first = 1
