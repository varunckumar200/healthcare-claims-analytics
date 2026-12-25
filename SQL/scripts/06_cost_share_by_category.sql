-- Project: Healthcare Claims Analytics
-- File: 06_cost_share_by_category.sql
-- Purpose: Calculate each service category's share of total incurred claims.

WITH category_summary AS (
    SELECT
        service_category,
        COUNT(claim_id) AS total_claims,
        SUM(incurred_amount) AS total_incurred
    FROM claims
    GROUP BY service_category
)

SELECT
    service_category,
    total_claims,
    ROUND(total_incurred, 2) AS total_incurred,
    ROUND(
        total_incurred * 100.0 /
        SUM(total_incurred) OVER (),
        2
    ) AS percentage_of_total
FROM category_summary
ORDER BY percentage_of_total DESC;