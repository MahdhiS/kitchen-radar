-- STOP. One inspection has only one score, so our key is right (notebook 1, section 3.1)

select
    camis,
    inspection_date,
    inspection_type,
    count(distinct score) as different_scores
from {{ ref('inspections') }}
group by camis, inspection_date, inspection_type
having count(distinct score) > 1