-- STOP. Every restaurant ID (camis) has 8 characters (I-14)
-- This query looks for bad rows. No rows = the test passes

select camis
from {{ ref('inspections') }}
where length(camis) <> 8