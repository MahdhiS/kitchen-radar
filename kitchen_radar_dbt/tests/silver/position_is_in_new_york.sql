-- WARN. The position on the map is in or very near New York City
-- The limits are our own: a little wider than the smallest and largest values in our data
{{ config(severity = 'warn') }}

select camis, latitude, longitude
from {{ ref('inspections') }}
where latitude not between 40.4 and 41.0
   or longitude not between -74.3 and -73.6
