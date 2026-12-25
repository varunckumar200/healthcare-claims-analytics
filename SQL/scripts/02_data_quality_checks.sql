
-- Project: Healthcare Claims Analytics
-- File: 02_data_quality_checks.sql
-- Purpose: Validate the integrity of synthetic healthcare data.

-- 1. Check whether every claim is linked to an existing member.
SELECT COUNT(*) AS claims_without_members
FROM claims c
LEFT JOIN members m
    ON c.member_id = m.member_id
WHERE m.member_id IS NULL;


-- 2. Check whether every enrollment record is linked to an existing member.
SELECT COUNT(*) AS enrollment_without_members
FROM member_enrollment e
LEFT JOIN members m
    ON e.member_id = m.member_id
WHERE m.member_id IS NULL;


-- 3. Identify duplicate member-month records.
SELECT
    member_id,
    enrollment_month,
    COUNT(*) AS record_count
FROM member_enrollment
GROUP BY
    member_id,
    enrollment_month
HAVING COUNT(*) > 1;


-- 4. Identify duplicate claim IDs.
SELECT
    claim_id,
    COUNT(*) AS record_count
FROM claims
GROUP BY claim_id
HAVING COUNT(*) > 1;


-- 5. Identify claims with missing or invalid financial amounts.
SELECT COUNT(*) AS invalid_claim_amounts
FROM claims
WHERE incurred_amount IS NULL
   OR incurred_amount < 0
   OR paid_amount IS NULL
   OR paid_amount < 0
   OR paid_amount > incurred_amount;


-- 6. Check whether claim payment information matches claim status.
SELECT COUNT(*) AS inconsistent_claim_status
FROM claims
WHERE (claim_status = 'Paid'
       AND (paid_amount <= 0 OR paid_date IS NULL OR paid_date = ''))
   OR (claim_status = 'Pending'
       AND (paid_amount <> 0 OR paid_date IS NOT NULL AND paid_date <> ''));


-- 7. Identify members without exactly 12 distinct valid 2025 enrollment months.
SELECT
    m.member_id,
    COUNT(e.enrollment_month) AS total_enrollment_records,
    COUNT(DISTINCT CASE
        WHEN e.enrollment_month IN (
            '2025-01', '2025-02', '2025-03',
            '2025-04', '2025-05', '2025-06',
            '2025-07', '2025-08', '2025-09',
            '2025-10', '2025-11', '2025-12'
        )
        THEN e.enrollment_month
    END) AS valid_enrollment_months
FROM members m
LEFT JOIN member_enrollment e
    ON m.member_id = e.member_id
GROUP BY m.member_id
HAVING COUNT(e.enrollment_month) <> 12
    OR COUNT(DISTINCT CASE
        WHEN e.enrollment_month IN (
            '2025-01', '2025-02', '2025-03',
            '2025-04', '2025-05', '2025-06',
            '2025-07', '2025-08', '2025-09',
            '2025-10', '2025-11', '2025-12'
        )
        THEN e.enrollment_month
    END) <> 12;



-- 8. Identify claims with missing, invalid, or out-of-range service dates.
SELECT COUNT(*) AS invalid_service_dates
FROM claims
WHERE service_date IS NULL
   OR date(service_date) IS NULL
   OR date(service_date) < '2025-01-01'
   OR date(service_date) > '2025-12-31';


-- 9. Identify claims paid before the service date.
SELECT COUNT(*) AS payments_before_service
FROM claims
WHERE paid_date IS NOT NULL
  AND paid_date <> ''
  AND date(paid_date) < date(service_date);


-- 10. Summarize claim counts and incurred amounts by line of business.
SELECT
    m.line_of_business,
    COUNT(*) AS claim_count,
    ROUND(SUM(c.incurred_amount), 2) AS total_incurred
FROM claims c
INNER JOIN members m
    ON c.member_id = m.member_id
GROUP BY m.line_of_business
ORDER BY m.line_of_business;
