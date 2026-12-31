-- WARN, and STOP if there are more than 360 complaints
-- We use the bbl to find the restaurant. Both tables must write it in the same way: 10 digits
-- All of them have 10 digits today (notebook 2, section 3.2). An empty bbl is not a problem here
-- 360 is about one normal week of new complaints (notebook 2, section 6)
{{ config(warn_if = '>0', error_if = '>360') }}

select unique_key, bbl
from {{ ref('complaints') }}
where length(bbl) <> 10