
-- Project: Healthcare Claims Analytics
-- File: 14_cumulative_development_factors.sql
-- Purpose: Calculate cumulative development factors using volume-weighted factors.
--
-- Methodology:
-- Age-to-age factors are taken from Query 13
-- (volume-weighted development factors).
-- Factors are hardcoded using four decimal places.
-- If Query 13 factors change, update the values below.
-- Cumulative factors are calculated by multiplying
-- all remaining age-to-age factors through development month 6.
-- Development month 6 has a CDF of 1.0000 because
-- it is the end of the selected development horizon.
--
-- These factors project through month 6, not to ultimate claims.

WITH development_factors AS (
    SELECT 0 AS development_month, 7.4004 AS age_to_age_factor
    UNION ALL SELECT 1, 1.9413
    UNION ALL SELECT 2, 1.4927
    UNION ALL SELECT 3, 1.3366
    UNION ALL SELECT 4, 1.2518
    UNION ALL SELECT 5, 1.0869
),

cumulative_factors AS (
    SELECT
        development_month,
        age_to_age_factor,
        CASE
            WHEN development_month = 0
                THEN 7.4004 * 1.9413 * 1.4927
                     * 1.3366 * 1.2518 * 1.0869
            WHEN development_month = 1
                THEN 1.9413 * 1.4927 * 1.3366
                     * 1.2518 * 1.0869
            WHEN development_month = 2
                THEN 1.4927 * 1.3366 * 1.2518 * 1.0869
            WHEN development_month = 3
                THEN 1.3366 * 1.2518 * 1.0869
            WHEN development_month = 4
                THEN 1.2518 * 1.0869
            WHEN development_month = 5
                THEN 1.0869
        END AS cumulative_development_factor
    FROM development_factors

    UNION ALL

    SELECT
        6 AS development_month,
        NULL AS age_to_age_factor,
        1.0000 AS cumulative_development_factor
)

SELECT
    development_month,
    age_to_age_factor,
    ROUND(cumulative_development_factor, 4)
        AS cumulative_development_factor
FROM cumulative_factors
ORDER BY development_month;
