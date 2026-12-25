
-- Project: Healthcare Claims Analytics
-- File: 10_paid_claims_development.sql
-- Purpose: Analyze cumulative paid claims by service month and development month.

WITH paid_claims AS (
    SELECT
        strftime('%Y-%m', service_date) AS service_month,

        (
            CAST(strftime('%Y', paid_date) AS INTEGER)
            - CAST(strftime('%Y', service_date) AS INTEGER)
        ) * 12
        +
        (
            CAST(strftime('%m', paid_date) AS INTEGER)
            - CAST(strftime('%m', service_date) AS INTEGER)
        ) AS development_month,

        paid_amount
    FROM claims
    WHERE paid_date IS NOT NULL
      AND paid_date <> ''
),

monthly_development AS (
    SELECT
        service_month,
        development_month,
        SUM(paid_amount) AS monthly_paid
    FROM paid_claims
    GROUP BY
        service_month,
        development_month
)

SELECT
    service_month,
    development_month,
    ROUND(monthly_paid, 2) AS monthly_paid,
    ROUND(
        SUM(monthly_paid) OVER (
            PARTITION BY service_month
            ORDER BY development_month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ), 2
    ) AS cumulative_paid
FROM monthly_development
ORDER BY
    service_month,
    development_month;
