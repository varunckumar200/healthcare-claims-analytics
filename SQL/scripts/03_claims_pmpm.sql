
-- Project: Healthcare Claims Analytics
-- File: 03_claims_pmpm.sql
-- Purpose: Calculate incurred claims PMPM by line of business.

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
        SUM(c.incurred_amount) AS total_incurred
    FROM claims c
    INNER JOIN members m
        ON c.member_id = m.member_id
    GROUP BY m.line_of_business
)

SELECT
    c.line_of_business,
    ROUND(c.total_incurred, 2) AS total_incurred,
    mm.total_member_months,
    ROUND(
        c.total_incurred / mm.total_member_months, 2
    ) AS incurred_pmpm
FROM claims_summary c
INNER JOIN member_months mm
    ON c.line_of_business = mm.line_of_business
ORDER BY c.line_of_business;
