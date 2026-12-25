
-- Project: Healthcare Claims Analytics
-- File: 05_average_cost_by_category.sql
-- Purpose: Calculate average incurred claim cost by service category.

SELECT
    service_category,
    COUNT(claim_id) AS total_claims,
    ROUND(SUM(incurred_amount), 2) AS total_incurred,
    ROUND(AVG(incurred_amount), 2) AS average_cost_per_claim
FROM claims
GROUP BY service_category
ORDER BY average_cost_per_claim DESC;
