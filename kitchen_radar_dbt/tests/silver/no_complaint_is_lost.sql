-- STOP. Every complaint in bronze is also in silver (data reconciliation)
-- Bronze has more rows, because it has the old versions too. But both must have the same complaints
-- Nothing in our SQL should remove a whole complaint. So even 1 lost complaint is our mistake

select distinct bronze.unique_key
from {{ source('bronze', 'complaints') }} as bronze
left join {{ ref('complaints') }} as silver
    on bronze.unique_key = silver.unique_key
where silver.unique_key is null