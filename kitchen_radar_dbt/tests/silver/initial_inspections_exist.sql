-- STOP. The inspections that we want to predict are still coming in
-- The city does about 300 of them in a week (notebook 1, section 5.2)
-- So 0 in the last 30 days is not bad luck: the city probably renamed this type

select count(*) as how_many
from {{ ref('inspections') }}
where inspection_type = 'Cycle Inspection / Initial Inspection'
  and inspection_date >= date_sub(record_date, 30)
having count(*) = 0
