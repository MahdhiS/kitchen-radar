-- WARN, and STOP if there are more than 1,000 rows (about one week of visits)
-- try_cast makes a value empty if it cannot convert it. Here we find these values
{{ config(warn_if = '>0', error_if = '>1000') }}

select camis, score, inspection_date, grade_date, latitude, longitude
from {{ source('bronze', 'inspections') }}
where (score is not null and try_cast(score as int) is null)
   or (inspection_date is not null and try_cast(inspection_date as date) is null)
   or (grade_date is not null and try_cast(grade_date as date) is null)
   or (latitude is not null and try_cast(latitude as double) is null)
   or (longitude is not null and try_cast(longitude as double) is null)
