-- STOP. This test checks our own SQL, not the city's data
-- We remove only the exact copies, about 0.1%. If more than 5% is gone,
-- we probably made a mistake in inspections.sql, so we stop and think twice

with bronze as (
    select count(*) as bronze_rows
    from {{ source('bronze', 'inspections') }}
),

silver as (
    select count(*) as silver_rows
    from {{ ref('inspections') }}
)

select bronze_rows, silver_rows
from bronze
cross join silver
where silver_rows < bronze_rows * 0.95