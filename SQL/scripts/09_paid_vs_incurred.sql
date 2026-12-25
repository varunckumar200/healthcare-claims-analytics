-- Project: Healthcare Claims Analytics
-- File: 09_paid_vs_incurred.sql
-- Purpose: Compare paid and incurred claims by line of business.

SELECT
    m.line_of_business,
    COUNT(c.claim_id) AS total_claims,
    ROUND(SUM(c.incurred_amount), 2) AS total_incurred,
    ROUND(SUM(c.paid_amount), 2) AS total_paid,
    ROUND(
        SUM(c.incurred_amount - c.paid_amount), 2
    ) AS unpaid_amount,
    ROUND(
        SUM(c.paid_amount) * 100.0 /
        SUM(c.incurred_amount), 2
    ) AS paid_to_incurred_percentage
FROM claims c
INNER JOIN members m
    ON c.member_id = m.member_id
GROUP BY m.line_of_business
ORDER BY m.line_of_business;