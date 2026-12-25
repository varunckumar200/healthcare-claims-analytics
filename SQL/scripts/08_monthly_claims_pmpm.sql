-- Project: Healthcare Claims Analytics
-- File: 08_monthly_claims_pmpm.sql
-- Purpose: Calculate monthly incurred claims PMPM by line of business.

WITH monthly_enrollment AS (
    SELECT
        m.line_of_business,
        e.enrollment_month,
        SUM(e.member_months) AS total_member_months
    FROM members m
    INNER JOIN member_enrollment e
        ON m.member_id = e.member_id
    GROUP BY
        m.line_of_business,
        e.enrollment_month
),

monthly_claims AS (
    SELECT
        m.line_of_business,
        strftime('%Y-%m', c.service_date) AS service_month,
        SUM(c.incurred_amount) AS total_incurred
    FROM claims c
    INNER JOIN members m
        ON c.member_id = m.member_id
    GROUP BY
        m.line_of_business,
        strftime('%Y-%m', c.service_date)
)

SELECT
    c.line_of_business,
    c.service_month,
    ROUND(c.total_incurred, 2) AS total_incurred,
    e.total_member_months,
    ROUND(
        c.total_incurred / e.total_member_months,
        2
    ) AS incurred_pmpm
FROM monthly_claims c
INNER JOIN monthly_enrollment e
    ON c.line_of_business = e.line_of_business
    AND c.service_month = e.enrollment_month
ORDER BY
    c.line_of_business,
    c.service_month;