-- WARN. A bbl has 10 digits, and the first digit is the borough
{{ config(severity = 'warn') }}

select camis, boro, bbl
from {{ ref('inspections') }}
where length(bbl) <> 10
   or (boro = 'Manhattan' and bbl not like '1%')
   or (boro = 'Bronx' and bbl not like '2%')
   or (boro = 'Brooklyn' and bbl not like '3%')
   or (boro = 'Queens' and bbl not like '4%')
   or (boro = 'Staten Island' and bbl not like '5%')
