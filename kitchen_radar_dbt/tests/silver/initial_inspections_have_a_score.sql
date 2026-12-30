-- WARN, and STOP if there are more than 300 visits
-- Every inspection that we want to predict should have a score (notebook 1, section 4.2)
-- 300 is about one week of visits (notebook 1, section 5.2). So a whole week is missing
{{ config(warn_if = '>0', error_if = '>300') }}

select distinct camis, inspection_date
from {{ ref('inspections') }}
where inspection_type = 'Cycle Inspection / Initial Inspection'
  and score is null