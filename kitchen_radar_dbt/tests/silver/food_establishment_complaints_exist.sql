-- STOP. New complaints of the type Food Establishment are still coming in
-- We ask the city for this exact name. If the city renames it, we do not get these complaints any more

select count(*) as how_many
from {{ ref('complaints') }}
where complaint_type = 'Food Establishment'
  and created_date >= (select date_sub(max(load_date), 30) from {{ ref('complaints') }})
having count(*) = 0
