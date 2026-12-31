-- STOP. New complaints about restaurants are still coming in
-- The gold layer looks for this exact text. If the city changes the text, gold finds nothing

select count(*) as how_many
from {{ ref('complaints') }}
where location_type = 'Restaurant/Bar/Deli/Bakery'
  and created_date >= (select date_sub(max(load_date), 30) from {{ ref('complaints') }})
having count(*) = 0
