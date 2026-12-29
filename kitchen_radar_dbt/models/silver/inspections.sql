-- Clean restaurant inspections. One row = one violation at one inspection
-- We leave out the city's :id, because it is different even for exact copies
select distinct
        -- The restaurant
    camis,
    nullif(dba, 'N/A') as dba,
    cuisine_description,
    phone,

    -- The address
    nullif(boro, '0') as boro,
    case
        when building in ('N/A', '0', '00', '000') then null
        else building
    end as building,
    nullif(street, 'N/A') as street,
    zipcode,
    nullif(try_cast(latitude as double), 0) as latitude,
    nullif(try_cast(longitude as double), 0) as longitude,

    -- The area codes
    community_board,
    council_district,
    census_tract,
    case
        when bin like '%000000' then null
        else bin
    end as bin,
    case
        when length(bbl) = 1 then null
        when bbl like '%000000000' then null
        else bbl
    end as bbl,
    nta,

    -- The inspection
    try_cast(inspection_date as date) as inspection_date,
    inspection_type,
    action,
    try_cast(score as int) as score,
    grade,
    try_cast(grade_date as date) as grade_date,

    -- The violation
    violation_code,
    violation_description,
    critical_flag,

    -- When the data is from
    try_cast(record_date as date) as record_date,
    load_date

from {{ source('bronze', 'inspections') }}