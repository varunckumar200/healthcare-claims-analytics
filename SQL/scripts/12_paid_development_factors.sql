
-- Project: Healthcare Claims Analytics
-- File: 12_paid_development_factors.sql
-- Purpose: Calculate arithmetic average paid claims age-to-age development factors.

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
),

cumulative_development AS (
    SELECT
        service_month,
        development_month,
        SUM(monthly_paid) OVER (
            PARTITION BY service_month
            ORDER BY development_month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_paid
    FROM monthly_development
),

development_factors AS (
    SELECT
        service_month,
        development_month,
        cumulative_paid,

        LAG(cumulative_paid) OVER (
            PARTITION BY service_month
            ORDER BY development_month
        ) AS prior_cumulative_paid

    FROM cumulative_development
)

SELECT
    development_month,
    ROUND(
        AVG(cumulative_paid / prior_cumulative_paid),
        4
    ) AS average_development_factor
FROM development_factors
WHERE prior_cumulative_paid IS NOT NULL
GROUP BY development_month
ORDER BY development_month;
