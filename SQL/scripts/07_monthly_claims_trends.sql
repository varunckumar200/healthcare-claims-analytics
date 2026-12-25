-- Project: Healthcare Claims Analytics
-- File: 07_monthly_claims_trends.sql
-- Purpose: Calculate monthly incurred claims by line of business.

SELECT
    m.line_of_business,
    strftime('%Y-%m', c.service_date) AS service_month,
    COUNT(c.claim_id) AS total_claims,
    ROUND(SUM(c.incurred_amount), 2) AS total_incurred
FROM claims c
INNER JOIN members m
    ON c.member_id = m.member_id
GROUP BY
    m.line_of_business,
    strftime('%Y-%m', c.service_date)
ORDER BY
    m.line_of_business,
    service_month;