-- STOP. The same violation is only once in one inspection (I-01)

select
    camis,
    inspection_date,
    inspection_type,
    violation_code,
    count(*) as how_many
from {{ ref('inspections') }}
group by camis, inspection_date, inspection_type, violation_code
having count(*) > 1