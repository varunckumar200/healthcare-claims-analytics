# Healthcare Claims Analytics – SQL Project

## 1. Project Overview

This project demonstrates SQL programming and healthcare actuarial analytics using synthetic health insurance data.

The analysis covers three lines of business:

- Commercial
- Medicaid
- Medicare Advantage

**Dataset overview:**

| Metric | Value |
|---|---:|
| Members | 2,000 |
| Enrollment records | 24,000 |
| Healthcare claims | 30,000 |
| Data period | January–December 2025 |
| Lines of business | 3 |
| States represented | 8 |

The project uses SQL and SQLite to perform data validation, claims analysis, utilization analysis, paid claims development, and an illustrative unpaid claims development calculation.

All data are synthetic and were generated for educational and portfolio purposes.

## 2. Dataset and Data Sources

This project uses a synthetic healthcare claims dataset generated using Python. No actual member information, patient records, or proprietary health plan data were used.

The dataset consists of three CSV files:

| Dataset | Description | Records |
|---|---|---:|
| `members.csv` | Member-level information, including line of business and state | 2,000 |
| `member_enrollment.csv` | Monthly enrollment records for each member during 2025 | 24,000 |
| `claims.csv` | Healthcare claims containing service dates, payment information, service categories, and incurred amounts | 30,000 |

**Data characteristics:**

- Reporting period: January–December 2025.
- Lines of business: Commercial, Medicaid, and Medicare Advantage.
- Geographic coverage: Eight states.
- Claims service categories: Inpatient, Professional, Outpatient, and Pharmacy.
- All records were generated programmatically using Python with a fixed random seed to support reproducibility.

**Data source:** Original synthetic data generated specifically for this portfolio project. No external claims dataset was used.

## 3. Project Structure

```text
healthcare-claims-analytics/
│
├── SQL/
│   ├── README.md
│   └── scripts/
│       ├── 01_create_tables.sql
│       ├── 02_data_quality_checks.sql
│       ├── 03_claims_pmpm_by_lob.sql
│       ├── 04_claims_utilization_by_lob.sql
│       ├── 05_average_cost_by_category.sql
│       ├── 06_cost_share_by_category.sql
│       ├── 07_monthly_claims_trends.sql
│       ├── 08_monthly_claims_pmpm.sql
│       ├── 09_paid_vs_incurred.sql
│       ├── 10_paid_claims_development.sql
│       ├── 11_cumulative_paid_percentages.sql
│       ├── 12_arithmetic_average_development_factors.sql
│       ├── 13_volume_weighted_development_factors.sql
│       ├── 14_cumulative_development_factors.sql
│       └── 15_illustrative_unpaid_claims.sql
│
├── Python/
│   └── 01_generate_synthetic_data.py
│
└── data/
    ├── members.csv
    ├── member_enrollment.csv
    └── claims.csv
```

## 4. Data Quality and Validation

Data quality checks were performed to identify missing records, duplicate records, invalid amounts, inconsistent statuses, and date-related issues.

| Validation Check | Result |
|---|---:|
| Claims without matching members | 0 |
| Enrollment records without matching members | 0 |
| Duplicate member-month records | None |
| Duplicate claim IDs | None |
| Invalid claim amounts | 0 |
| Inconsistent claim statuses | 0 |
| Members without exactly 12 distinct valid 2025 enrollment months | None |
| Missing, invalid, or out-of-range service dates | 0 |
| Payments before service dates | 0 |

**Claims summary by line of business:**

| Line of Business | Claim Count | Total Incurred Claims |
|---|---:|---:|
| Commercial | 10,227 | $51,374,035.73 |
| Medicaid | 9,979 | $50,290,101.33 |
| Medicare Advantage | 9,794 | $49,021,102.29 |
| **Total** | **30,000** | **$150,685,239.35** |

The validation checks returned no identified data quality exceptions in the generated dataset.

## 5. Claims Analytics

### 5.1 Incurred Claims PMPM

Incurred claims per member per month (PMPM) were calculated by dividing total incurred claims by total member months.

| Line of Business | Total Incurred Claims | Member Months | Incurred PMPM |
|---|---:|---:|---:|
| Commercial | $51,374,035.73 | 8,136 | $6,314.41 |
| Medicaid | $50,290,101.33 | 7,908 | $6,359.40 |
| Medicare Advantage | $49,021,102.29 | 7,956 | $6,161.53 |

### 5.2 Claims Utilization

Claims utilization was calculated as the number of claims per 1,000 member months.

| Line of Business | Claim Count | Member Months | Claims per 1,000 Member Months |
|---|---:|---:|---:|
| Commercial | 10,227 | 8,136 | 1,257.01 |
| Medicaid | 9,979 | 7,908 | 1,261.89 |
| Medicare Advantage | 9,794 | 7,956 | 1,231.02 |

This metric measures claim volume relative to enrollment. It does not represent unique members, visits, or individual services.

### 5.3 Average Incurred Cost by Service Category

Average incurred claim cost was calculated by dividing total incurred claims by the number of claims in each service category.

| Service Category | Claim Count | Total Incurred Claims | Average Incurred Cost |
|---|---:|---:|---:|
| Inpatient | 7,588 | $38,730,265.83 | $5,104.15 |
| Professional | 7,320 | $36,693,717.38 | $5,012.80 |
| Outpatient | 7,470 | $37,317,001.49 | $4,995.58 |
| Pharmacy | 7,622 | $37,944,254.65 | $4,978.25 |

### 5.4 Incurred Claims Cost Distribution

The share of total incurred claims was calculated for each service category.

| Service Category | Share of Total Incurred Claims |
|---|---:|
| Inpatient | 25.70% |
| Pharmacy | 25.18% |
| Outpatient | 24.76% |
| Professional | 24.35% |
| **Total** | **99.99%** |

The total is 99.99% due to rounding.

### 5.5 Monthly Claims Trends

Monthly incurred claims were summarized by service month and line of business for January through December 2025.

The analysis provides a monthly view of incurred claims and supports comparisons across Medicaid, Medicare Advantage, and Commercial.

The dataset was generated randomly and does not intentionally incorporate seasonality, utilization changes, or other real-world claims patterns. Therefore, observed monthly differences should not be interpreted as evidence of actual seasonal trends.

### 5.6 Monthly Incurred Claims PMPM

Monthly incurred claims PMPM was calculated by dividing monthly incurred claims by the corresponding monthly member months for each line of business.

This analysis demonstrates how claims costs can be monitored relative to enrollment over time.

Monthly incurred PMPM is not fully decomposed into utilization, unit cost, and service mix. Further analysis of these components would help identify the underlying drivers of healthcare cost changes and distinguish changes in service utilization from changes in average claim costs and service category composition.

## 6. Paid Versus Incurred Claims

Paid and incurred claims were compared by line of business. Unpaid claims were calculated as incurred claims minus paid claims.

| Line of Business | Total Incurred Claims | Total Paid Claims | Unpaid Claims | Paid-to-Incurred Ratio |
|---|---:|---:|---:|---:|
| Commercial | $51,374,035.73 | $43,823,181.73 | $7,550,854.00 | 85.30% |
| Medicaid | $50,290,101.33 | $42,731,722.35 | $7,558,378.98 | 84.97% |
| Medicare Advantage | $49,021,102.29 | $41,729,564.67 | $7,291,537.62 | 85.13% |

The unpaid amounts represent the difference between incurred and paid claims in the synthetic dataset. They should not be interpreted as a complete estimate of IBNR or ultimate claims liabilities.

## 7. Claims Development Analysis

### 7.1 Paid Claims Development Triangle

A paid claims development triangle was constructed using service month as the claim cohort and the number of months between service and payment as the development period.

The analysis includes:

- Service cohorts from January through December 2025.
- Development periods from month 0 through month 6.
- Cumulative paid claims by service cohort and development period.

The resulting triangle contains 84 cohort-development observations.

### 7.2 Cumulative Paid Claims Percentages

Cumulative paid claims percentages were calculated by dividing cumulative paid claims at each development period by the cumulative paid claims observed at development month 6 for the corresponding cohort.

For example, the January 2025 cohort had the following cumulative paid percentages:

| Development Month | Cumulative Paid Percentage |
|---|---:|
| 0 | 2.52% |
| 1 | 18.48% |
| 2 | 35.52% |
| 3 | 55.41% |
| 4 | 72.33% |
| 5 | 91.08% |
| 6 | 100.00% |

These percentages are based on the maximum observed development period in the dataset, not a separately established ultimate claims amount.

### 7.3 Arithmetic Average Development Factors

Arithmetic average age-to-age development factors were calculated by averaging the individual cohort development factors for each development interval.

Each eligible cohort receives equal weight in the arithmetic average.

| Development Interval | Arithmetic Average Factor |
|---|---:|
| 0–1 | 8.0280 |
| 1–2 | 1.9447 |
| 2–3 | 1.4933 |
| 3–4 | 1.3364 |
| 4–5 | 1.2520 |
| 5–6 | 1.0872 |

### 7.4 Volume-Weighted Development Factors

Volume-weighted age-to-age development factors were calculated by dividing the sum of cumulative paid claims at the later development period by the sum of cumulative paid claims at the earlier development period.

This approach gives greater weight to cohorts with larger cumulative paid claim amounts.

| Development Interval | Volume-Weighted Factor |
|---|---:|
| 0–1 | 7.4004 |
| 1–2 | 1.9413 |
| 2–3 | 1.4927 |
| 3–4 | 1.3366 |
| 4–5 | 1.2518 |
| 5–6 | 1.0869 |

### 7.5 Cumulative Development Factors

Cumulative development factors (CDFs) were calculated by multiplying the applicable volume-weighted age-to-age factors from each development period through development month 6.

| Development Month | Age-to-Age Factor | Cumulative Development Factor |
|---|---:|---:|
| 0 | 7.4004 | 38.9984 |
| 1 | 1.9413 | 5.2698 |
| 2 | 1.4927 | 2.7146 |
| 3 | 1.3366 | 1.8186 |
| 4 | 1.2518 | 1.3606 |
| 5 | 1.0869 | 1.0869 |
| 6 | N/A | 1.0000 |

The development month 6 CDF is 1.0000 because no additional development periods are included beyond month 6.

**Development Methodology Sensitivity**

Both arithmetic-average and volume-weighted development factors were evaluated to assess the sensitivity of claims development estimates to the selected averaging methodology.

The newest development interval produced an arithmetic-average factor of 8.0280 compared with a volume-weighted factor of 7.4004. When these respective methods are applied across all development intervals, the resulting cumulative development factors at development month 0 are approximately 42.41 and 39.00, respectively. Differences were substantially smaller at more mature development ages.

This comparison demonstrates that the selected development methodology can affect estimated unpaid claims, particularly for less mature periods. Neither approach is universally superior; methodology selection should consider the underlying claims experience, volume, stability, and actuarial judgment.

## 8. Illustrative Unpaid Claims Development

An additional SQL analysis estimates illustrative additional paid claims development by line of business.

**Valuation date:** December 31, 2025

**Methodology:**

1. January through June 2025 service cohorts were used as the training period.
2. Cumulative paid claims were calculated by cohort and development month.
3. Volume-weighted age-to-age development factors were calculated using the training cohorts.
4. Cumulative development factors were calculated through development month 6.
5. The resulting factors were applied to July through December 2025 projection cohorts.
6. Paid claims through the December 31, 2025 valuation date were compared with projected paid claims through development month 6.
7. Illustrative additional paid claims development was calculated as projected paid claims through development month 6 less observed cumulative paid claims at the valuation date.

**Results by line of business:**

| Line of Business | Illustrative Additional Paid Claims Development |
|---|---:|
| Commercial | $11,470,412.47 |
| Medicaid | $13,664,438.91 |
| Medicare Advantage | $13,351,769.81 |
| **Total** | **$38,486,621.19** |

The analysis produced 18 projection results, representing six projection cohorts across three lines of business.

**Example: Commercial December 2025 Cohort**

| Metric | Amount |
|---|---:|
| Observed cumulative paid claims | $91,283.52 |
| Remaining development factor | 37.5446 |
| Projected paid claims through development month 6 | $3,427,202.60 |
| Illustrative additional paid claims development | $3,335,919.08 |

**Limitations:**

- The dataset is synthetic and does not represent actual healthcare claims experience.
- Development is projected only through month 6; development beyond month 6 is not projected.
- Pending claims are excluded from the paid-claims development triangle.
- Development factors are pooled across the three lines of business rather than calculated separately for each line of business.
- The analysis estimates additional paid claims development relative to payments observed at the valuation date. It is not a production IBNR calculation or a complete estimate of ultimate claims liabilities.
- **Limited integration of claims development and PMPM trends:** The project estimates additional paid claims development using historical development factors. However, these estimates are not incorporated into the monthly incurred PMPM trend analysis to produce completion-adjusted PMPM results. Integrating claims development estimates with monthly PMPM trends would provide a more complete view of underlying healthcare cost patterns.

### 8.1 Population Size, Credibility, and Claims Volatility

The synthetic dataset contains 2,000 members across Commercial, Medicaid, and Medicare Advantage lines of business. Although this provides sufficient data for demonstrating SQL queries and actuarial analytical techniques, the relatively small population may produce greater variability in claims experience than would typically be observed in a larger insurance portfolio.

In particular:

- Individual high-cost claims can have a disproportionate impact on aggregate incurred claims and PMPM.
- Late-reported or late-paid claims can materially affect paid-versus-incurred comparisons and claims development patterns.
- Changes in observed PMPM may reflect random claims volatility or payment timing rather than genuine changes in utilization or underlying medical cost trends.
- The development factors and illustrative unpaid claims estimates may be sensitive to the limited volume of claims and the synthetic nature of the dataset.

In a production actuarial setting, additional considerations would include evaluating claim-level volatility, population credibility, exposure volume, high-cost claimant impacts, historical development stability, and the appropriateness of selected development assumptions.

The results in this project are intended to demonstrate analytical methods and SQL programming rather than establish credible production-level pricing or reserve estimates.

## 9. Technical Skills Demonstrated

- SQL programming and query development from scratch.
- Relational database design and table creation.
- Primary keys, foreign keys, and data validation.
- INNER JOIN and LEFT JOIN operations.
- Common Table Expressions (CTEs).
- Recursive CTEs.
- Subqueries and aggregate functions.
- GROUP BY and HAVING clauses.
- CASE expressions and conditional logic.
- Date functions and date-based calculations.
- Window functions and LAG.
- Cumulative claims calculations.
- Paid claims development triangles.
- Arithmetic and volume-weighted development factors.
- Cumulative development factors.
- Data quality checks and reconciliation.

## 10. Actuarial Applications

The analyses demonstrate SQL applications relevant to health insurance actuarial and financial analytics, including:

- Claims valuation and reserve analysis.
- Paid versus incurred claims monitoring.
- Claims development and development factor calculations.
- PMPM analysis.
- Claims utilization analysis.
- Service category cost analysis.
- Medicaid, Medicare Advantage, and Commercial reporting.
- Pricing and financial performance analysis.
- Claims experience monitoring and data validation.

## 11. Tools and Technologies

- **SQL:** Query development and healthcare claims analysis.
- **SQLite:** Relational database management.
- **DB Browser for SQLite:** Database creation, data import, and query execution.
- **Python:** Synthetic healthcare data generation.

## 12. Data Disclaimer

All member, enrollment, and claims records used in this project are synthetic and were generated for educational and portfolio purposes.

The results are illustrative and should not be interpreted as actual health plan experience, financial results, pricing recommendations, or production actuarial reserve estimates.

The project uses simplified assumptions and a limited development period. Actual actuarial work would require appropriate data validation, consideration of claim completion and reporting patterns, evaluation of assumptions, and additional actuarial judgment.

## 13. Project Status

**Completed.** SQL query development, data generation, data quality validation, claims analytics, actuarial calculations, testing, and project documentation have been completed. The SQL project is ready for portfolio presentation.

All SQL scripts and supporting documentation are included in the project repository.
