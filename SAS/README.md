# Health Insurance Actuarial Claims Experience, Pricing & Valuation Analysis Using SAS

## 1. Project Overview

This project uses SAS 9.4 to perform healthcare claims analytics and actuarial financial analysis across three health insurance lines of business (LOBs):

- Commercial
- Medicaid
- Medicare Advantage

The analysis examines claims experience, incurred and paid claims, member-month exposure, per-member-per-month (PMPM) costs, utilization, service-category distributions, and paid claims development.

The project demonstrates how SAS programming can support actuarial valuation, claims experience monitoring, financial reporting, and pricing analysis.

**Note:** All data used in this project are synthetic and created for illustrative analytical purposes. They do not represent actual insurance company or member experience.

## 2. Business Objectives

The project addresses several actuarial and healthcare financial questions:

1. How do incurred and paid claims differ across lines of business?
2. What are the incurred claims PMPM and claims utilization rates?
3. Which healthcare service categories contribute most to incurred claims?
4. How do claims experience and utilization vary by service category and LOB?
5. What portion of incurred claims remains unpaid?
6. How do paid claims develop over successive payment development periods?
7. Do financial results reconcile across incurred, paid, and unpaid claims?

## 3. Dataset Description

The analysis uses three synthetic CSV datasets:

| Dataset | Records | Description |
|---|---:|---|
| Members | 2,000 | Member-level information, including LOB and state |
| Member Enrollment | 24,000 | Monthly enrollment and exposure records |
| Claims | 30,000 | Healthcare claims, service dates, payment dates, service categories, and financial amounts |

### Lines of Business

- Commercial
- Medicaid
- Medicare Advantage

### Claims Information

The claims dataset includes:

- Claim ID
- Member ID
- Service date
- Paid date
- Service category
- Claim status
- Incurred amount
- Paid amount

The enrollment dataset provides member-month exposure used in PMPM and utilization calculations.

## 4. Technical Tools and SAS Procedures

**Platform:** SAS Studio / SAS 9.4

**Programming techniques and procedures:**

- DATA steps for data processing and derived variables
- PROC IMPORT for importing CSV datasets
- PROC CONTENTS for reviewing dataset structures
- PROC SQL for data validation, aggregation, joins, and financial calculations
- PROC SORT for organizing development data
- PROC PRINT for reviewing analytical outputs
- PROC FREQ for categorical distributions
- PROC MEANS for descriptive statistics
- PROC SGPLOT for visualizing monthly claims experience

## 5. Data Quality and Validation

Six automated data quality checks were performed:

1. Duplicate claim IDs
2. Missing member IDs
3. Claims without matching member records
4. Invalid claim amounts, including missing or negative amounts and paid amounts exceeding incurred amounts
5. Invalid member-month exposure values
6. Duplicate member-month enrollment records

**Result:** All six checks returned zero exceptions.

Additional validation included reviewing service dates, payment dates, enrollment periods, and claims development records.

## 6. Claims Financial Analysis

Claims experience was summarized by line of business, including:

- Claim counts
- Total incurred claims
- Total paid claims
- Average claim severity
- Total member months
- Incurred claims PMPM
- Claims per 1,000 member months

### Key Results

| Metric | Commercial | Medicaid | Medicare Advantage |
|---|---:|---:|---:|
| Claim Count | 10,227 | 9,979 | 9,794 |
| Total Incurred | $51.37M | $50.29M | $49.02M |
| Total Paid | $43.82M | $42.73M | $41.73M |
| Average Claim Severity | $5,023.37 | $5,039.59 | $5,005.22 |
| Member Months | 8,136 | 7,908 | 7,956 |
| Incurred PMPM | $6,314.41 | $6,359.40 | $6,161.53 |
| Claims per 1,000 Member Months | 1,257.01 | 1,261.89 | 1,231.02 |

### Observations

- Commercial had the highest total incurred claims.
- Medicaid had the highest incurred PMPM and claims utilization rate.
- Medicare Advantage had the lowest incurred PMPM.
- Average claim severity was relatively similar across all three LOBs.

## 7. Monthly Claims Experience

Monthly incurred claims and enrollment exposure were aggregated independently before being joined.

This approach prevents claim-level records from multiplying member-month exposure during one-to-many joins.

Monthly incurred PMPM was calculated by dividing monthly incurred claims by monthly member months.

A monthly incurred PMPM visualization was also generated using PROC SGPLOT.

### Monthly Incurred PMPM Visualization

![Monthly Incurred PMPM by Line of Business](SAS_Monthly_Incurred_PMPM.png)

## 8. Service Category Analysis

Claims were analyzed across four service categories:

- Inpatient
- Outpatient
- Pharmacy
- Professional

The analysis included:

- Claim counts by service category and LOB
- Total incurred claims
- Average claim severity
- Service-category share of total incurred claims
- Incurred PMPM by service category
- Claims per 1,000 member months by service category

Service-category PMPM results were reconciled against total LOB incurred PMPM.

**Result:** All three LOBs reconciled, with no material differences.

## 9. Paid Claims Development Analysis

Paid claims development was examined using service months and payment development months.

The analysis included:

1. Payment lag review
2. Paid claims development dataset creation
3. Incremental paid development triangle
4. Cumulative paid development triangle
5. Age-to-age development factors by service month
6. Volume-weighted age-to-age development factors
7. Cumulative development factors (CDFs)

### Volume-Weighted Age-to-Age Factors

| Development Month | Weighted Factor |
|---:|---:|
| 0 | 7.4004 |
| 1 | 1.9413 |
| 2 | 1.4927 |
| 3 | 1.3366 |
| 4 | 1.2518 |
| 5 | 1.0869 |

### Cumulative Development Factors

| Development Month | CDF |
|---:|---:|
| 0 | 39.0022 |
| 1 | 5.2703 |
| 2 | 2.7149 |
| 3 | 1.8187 |
| 4 | 1.3607 |
| 5 | 1.0869 |
| 6 | 1.0000 |

These factors demonstrate the mechanics of paid claims development and volume-weighted completion-factor calculations.

**Important limitation:** The synthetic dataset has simplified payment patterns, with development observations through month 6 for every service month. These factors are illustrative and should not be interpreted as validated actuarial estimates of ultimate claims.

## 10. Unpaid Claims Analysis

Claim-level unpaid amounts were calculated as:

`Unpaid Amount = Incurred Amount - Paid Amount`

Unpaid claims were summarized by LOB and claim status.

The synthetic dataset contains:

- 25,554 paid claims
- 4,446 pending claims

In this dataset, paid claims have no remaining unpaid balance, while pending claims have not yet received payments.

The analysis also examined unpaid amounts as a percentage of incurred claims and paid-to-incurred ratios.

**Important distinction:** These unpaid balances represent existing reported pending claims. They are not an independent estimate of incurred-but-not-reported (IBNR) claims or total unpaid claim liabilities. The dataset does not contain a separate claim reporting date to support a true reporting-delay analysis.

## 11. Financial Reconciliation

A final automated financial reconciliation was performed by line of business.

The reconciliation verifies:

`Total Incurred = Total Paid + Total Unpaid`

| Line of Business | Reconciliation Difference |
|---|---:|
| Commercial | $0.00 |
| Medicaid | $0.00 |
| Medicare Advantage | $0.00 |

**Result:** All three lines of business reconciled with zero differences.

## 12. Key Takeaways

This project demonstrates the application of SAS to healthcare actuarial and financial analysis, including:

- Healthcare claims data processing and quality assurance
- Incurred and paid claims analysis
- PMPM and utilization calculations
- Service-category experience analysis
- Paid claims development and completion factors
- Unpaid claims analysis
- Automated financial reconciliation
- Actuarial interpretation of analytical results and methodological limitations

The results illustrate how claims experience can be organized and analyzed to support actuarial valuation, financial monitoring, and pricing-related decision-making.

## 13. Limitations and Assumptions

- All datasets are synthetic and intended for demonstration.
- Results should not be interpreted as actual health insurance experience.
- Payment patterns are simplified.
- The paid claims development factors are illustrative rather than validated ultimate loss projections.
- No independent IBNR estimate is calculated because claim reporting dates and unreported claims are unavailable.
- The analysis does not incorporate all considerations required for a complete actuarial reserve or pricing study.

## 14. Repository Contents

```text
SAS/
├── 01_healthcare_claims_analytics.sas
└── README.md
```

The SAS program contains the data import, validation, calculations, analytical procedures, development analysis, and reconciliation steps.

## 15. How to Run

1. Open SAS Studio in SAS OnDemand for Academics.
2. Upload the three required CSV datasets.
3. Update the project directory macro variable to the directory containing the CSV files:

   `%let project_path=/your/project/directory;`

4. Open `01_healthcare_claims_analytics.sas`.
5. Run the complete program.
6. Review the SAS output tables and generated monthly incurred PMPM chart.

---

**Project:** Health Insurance Actuarial Claims Experience, Pricing & Valuation Analysis Using SAS

**Programming Language:** SAS

**Environment:** SAS Studio / SAS 9.4

**Data:** Synthetic healthcare claims and enrollment experience
