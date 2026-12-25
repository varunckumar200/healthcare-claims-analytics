
-- Project: Healthcare Claims Analytics
-- File: 15_illustrative_unpaid_claims.sql
-- Purpose: Estimate illustrative unpaid claims development through month 6.
-- Valuation date: December 31, 2025
--
-- Training cohorts: January-June 2025
-- Projection cohorts: July-December 2025
-- Development factors are volume-weighted and calculated across all LOBs.
--
-- Important:
-- This estimates additional paid development through month 6,
-- not ultimate claims or a complete IBNR reserve.

WITH RECURSIVE

-- 1. Set the valuation date
params AS (
    SELECT '2025-12-31' AS valuation_date
),

-- 2. Define development months
development_months AS (
    SELECT 0 AS development_month
    UNION ALL SELECT 1
    UNION ALL SELECT 2
    UNION ALL SELECT 3
    UNION ALL SELECT 4
    UNION ALL SELECT 5
    UNION ALL SELECT 6
),

-- 3. Identify January-June training cohorts
training_cohorts AS (
    SELECT DISTINCT
        strftime('%Y-%m', service_date) AS service_month
    FROM claims
    WHERE service_date >= '2025-01-01'
      AND service_date < '2025-07-01'
),

-- 4. Calculate paid claims by development month
training_monthly_paid AS (
    SELECT
        strftime('%Y-%m', c.service_date) AS service_month,

        (
            CAST(strftime('%Y', c.paid_date) AS INTEGER)
            - CAST(strftime('%Y', c.service_date) AS INTEGER)
        ) * 12
        +
        (
            CAST(strftime('%m', c.paid_date) AS INTEGER)
            - CAST(strftime('%m', c.service_date) AS INTEGER)
        ) AS development_month,

        SUM(c.paid_amount) AS monthly_paid

    FROM claims c
    CROSS JOIN params p
    WHERE c.paid_date IS NOT NULL
      AND c.paid_date <> ''
      AND date(c.paid_date) <= p.valuation_date
      AND c.service_date >= '2025-01-01'
      AND c.service_date < '2025-07-01'

    GROUP BY
        strftime('%Y-%m', c.service_date),
        development_month
),

-- 5. Create a complete development-month grid
training_grid AS (
    SELECT
        tc.service_month,
        dm.development_month,
        COALESCE(mp.monthly_paid, 0) AS monthly_paid

    FROM training_cohorts tc
    CROSS JOIN development_months dm
    LEFT JOIN training_monthly_paid mp
        ON tc.service_month = mp.service_month
        AND dm.development_month = mp.development_month
),

-- 6. Calculate cumulative paid claims
training_cumulative AS (
    SELECT
        service_month,
        development_month,

        SUM(monthly_paid) OVER (
            PARTITION BY service_month
            ORDER BY development_month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_paid

    FROM training_grid
),

-- 7. Calculate volume-weighted age-to-age factors
development_factors AS (
    SELECT
        current_period.development_month,

        SUM(next_period.cumulative_paid)
        / SUM(current_period.cumulative_paid)
            AS age_to_age_factor

    FROM training_cumulative current_period

    INNER JOIN training_cumulative next_period
        ON current_period.service_month = next_period.service_month
        AND next_period.development_month =
            current_period.development_month + 1

    GROUP BY current_period.development_month
),

-- 8. Calculate cumulative factors through development month 6
cumulative_factors AS (
    SELECT
        6 AS development_month,
        1.0 AS remaining_factor

    UNION ALL

    SELECT
        f.development_month,
        f.age_to_age_factor * cf.remaining_factor

    FROM cumulative_factors cf

    INNER JOIN development_factors f
        ON f.development_month = cf.development_month - 1
),

-- 9. Summarize July-December cohorts as of the valuation date
target_cohorts AS (
    SELECT
        m.line_of_business,
        strftime('%Y-%m', c.service_date) AS service_month,

        COUNT(c.claim_id) AS total_claims,

        (
            CAST(strftime('%Y', p.valuation_date) AS INTEGER)
            - CAST(strftime('%Y', c.service_date) AS INTEGER)
        ) * 12
        +
        (
            CAST(strftime('%m', p.valuation_date) AS INTEGER)
            - CAST(strftime('%m', c.service_date) AS INTEGER)
        ) AS observed_development_month,

        SUM(
            CASE
                WHEN c.paid_date IS NOT NULL
                 AND c.paid_date <> ''
                 AND date(c.paid_date) <= p.valuation_date
                THEN c.paid_amount
                ELSE 0
            END
        ) AS cumulative_paid

    FROM claims c

    INNER JOIN members m
        ON c.member_id = m.member_id

    CROSS JOIN params p

    WHERE c.service_date >= '2025-07-01'
      AND c.service_date < '2026-01-01'

    GROUP BY
        m.line_of_business,
        strftime('%Y-%m', c.service_date),
        observed_development_month
)

-- 10. Estimate paid claims through development month 6
SELECT
    t.line_of_business,
    t.service_month,
    t.total_claims,
    t.observed_development_month,

    ROUND(t.cumulative_paid, 2)
        AS cumulative_paid_as_of_valuation,

    ROUND(cf.remaining_factor, 4)
        AS remaining_development_factor,

    ROUND(
        t.cumulative_paid * cf.remaining_factor,
        2
    ) AS projected_paid_at_month_6,

    ROUND(
        (t.cumulative_paid * cf.remaining_factor)
        - t.cumulative_paid,
        2
    ) AS illustrative_unpaid_development

FROM target_cohorts t

INNER JOIN cumulative_factors cf
    ON t.observed_development_month = cf.development_month

ORDER BY
    t.line_of_business,
    t.service_month;
