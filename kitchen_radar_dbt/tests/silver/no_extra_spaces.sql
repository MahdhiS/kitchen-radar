-- WARN. No text has two spaces next to each other (I-21)
{{ config(severity = 'warn') }}

select camis, dba, street, cuisine_description
from {{ ref('inspections') }}
where dba like '%  %'
   or building like '%  %'
   or street like '%  %'
   or boro like '%  %'
   or cuisine_description like '%  %'
   or inspection_type like '%  %'
   or action like '%  %'
   or grade like '%  %'
   or violation_code like '%  %'
   or violation_description like '%  %'
   or critical_flag like '%  %'
   or council_district like '%  %'
   or nta like '%  %'
