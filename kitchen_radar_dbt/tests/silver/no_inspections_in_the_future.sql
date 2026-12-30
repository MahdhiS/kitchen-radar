-- WARN. An inspection cannot be later than the day when the city made the data
{{ config(severity = 'warn') }}

select camis, inspection_date, record_date
from {{ ref('inspections') }}
where inspection_date > record_date
