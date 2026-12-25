
-- Project: Healthcare Claims Analytics
-- File: 04_claims_utilization.sql
-- Purpose: Calculate claims utilization per 1,000 member months.

WITH member_months AS (
    SELECT
        m.line_of_business,
        SUM(e.member_months) AS total_member_months
    FROM members m
    INNER JOIN member_enrollment e
        ON m.member_id = e.member_id
    GROUP BY m.line_of_business
),

claims_summary AS (
    SELECT
        m.line_of_business,
        COUNT(c.claim_id) AS total_claims
    FROM claims c
    INNER JOIN members m
        ON c.member_id = m.member_id
    GROUP BY m.line_of_business
)

SELECT
    c.line_of_business,
    c.total_claims,
    mm.total_member_months,
    ROUND(
        (CAST(c.total_claims AS REAL) / mm.total_member_months) * 1000,
        2
    ) AS utilization_per_1000
FROM claims_summary c
INNER JOIN member_months mm
    ON c.line_of_business = mm.line_of_business
ORDER BY c.line_of_business;
