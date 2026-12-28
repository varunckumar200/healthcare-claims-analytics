# Healthcare Claims Analytics

A health actuarial analytics portfolio demonstrating SQL and Python applications in **health insurance pricing, valuation, and cost of care** across Commercial, Medicaid, and Medicare Advantage lines of business.

## 1. Project Overview

This project uses a synthetic healthcare claims dataset to demonstrate practical programming, data analysis, and actuarial methodologies relevant to health insurance.

The portfolio focuses on three areas:

- **Pricing:** Claims cost analysis, incurred PMPM, utilization, average claim costs, and service category cost drivers.
- **Valuation:** Paid versus incurred claims, claims development, development factors, and illustrative unpaid claims estimates.
- **Cost of Care (CoC):** Healthcare spending patterns, service category analysis, utilization metrics, and monthly claims trends.

The project currently includes SQL and Python implementations. R, SAS, and VBA components are planned as additional portfolio projects.

## 2. Dataset Overview

The project uses an original synthetic healthcare claims dataset generated using Python.

| Dataset characteristic | Description |
|---|---:|
| Members | 2,000 |
| Monthly enrollment records | 24,000 |
| Healthcare claims | 30,000 |
| Reporting period | January–December 2025 |
| Lines of business | 3 |
| States represented | 8 |
| Service categories | 4 |

**Lines of business:**
- Commercial
- Medicaid
- Medicare Advantage

**Service categories:**
- Inpatient
- Outpatient
- Professional
- Pharmacy

### Source files

| File | Description | Records |
|---|---|---:|
| `members.csv` | Member-level information, including line of business and state | 2,000 |
| `member_enrollment.csv` | Monthly enrollment and member-month information | 24,000 |
| `claims.csv` | Claims containing service dates, payment information, service categories, and incurred amounts | 30,000 |

The data were programmatically generated using a fixed random seed to support reproducibility.

No actual member information, patient records, or proprietary health plan data were used.

## 3. Repository Structure

```text
healthcare-claims-analytics/
│
├── data/
│   ├── members.csv
│   ├── member_enrollment.csv
│   └── claims.csv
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
│   ├── 01_generate_synthetic_data.py
│   ├── 02–11_standard_library_analytics_scripts.py
│   ├── 12_pandas_claims_analytics.py
│   ├── 13_numpy_claims_statistics.py
│   ├── 14_matplotlib_claims_trends.py
│   └── 15_openpyxl_claims_report.py
│
├── outputs/
│   ├── matplotlib_monthly_incurred_pmpm.png
│   └── openpyxl_claims_report.xlsx
│
└── README.md
```

The Python scripts numbered 02–11 use Python's standard library for healthcare claims processing and analytics. The numbered range above represents those scripts collectively.

## 4. SQL Analytics

SQL and SQLite are used to create relational tables, validate healthcare claims data, perform analytical queries, and demonstrate claims valuation methodologies.

### 4.1 Claims Pricing and Cost of Care

The SQL analysis includes:

- Incurred claims PMPM by line of business.
- Claims utilization per 1,000 member months.
- Average incurred claim cost by service category.
- Service category share of total incurred claims.
- Monthly incurred claims trends.
- Monthly incurred claims PMPM.
- Paid versus incurred claims analysis.

These analyses demonstrate how health actuaries can examine differences in healthcare spending, utilization, and claims costs across Commercial, Medicaid, and Medicare Advantage.

### 4.2 Claims Valuation and Development

The SQL project also demonstrates:

- Paid claims development triangles.
- Cumulative paid claims percentages.
- Arithmetic average age-to-age development factors.
- Volume-weighted age-to-age development factors.
- Cumulative development factors.
- Illustrative additional unpaid claims development.

The development analysis uses service month as the claims cohort and months between service and payment as the development period.

### 4.3 Illustrative Unpaid Claims Development

An illustrative claims development calculation was performed using:

- Valuation date: December 31, 2025.
- January–June 2025 service cohorts as the training period.
- July–December 2025 service cohorts as the projection period.
- Volume-weighted development factors.
- Development projected through month 6.

**Illustrative additional paid claims development:**

| Line of Business | Estimated Additional Paid Claims |
|---|---:|
| Commercial | $11,470,412.47 |
| Medicaid | $13,664,438.91 |
| Medicare Advantage | $13,351,769.81 |
| **Total** | **$38,486,621.19** |

These estimates represent illustrative additional paid claims development under simplified assumptions. They are not production IBNR estimates or complete estimates of ultimate claims liabilities.

Detailed SQL methodology, results, assumptions, and limitations are documented in [`SQL/README.md`](SQL/README.md).

## 5. Python Analytics

Python is used for synthetic data generation, healthcare claims analysis, numerical calculations, visualization, and Excel reporting.

The project contains 15 Python scripts.

### 5.1 Python Standard Library

Scripts 01–11 demonstrate Python fundamentals and standard-library capabilities, including:

- Generating reproducible synthetic healthcare claims data.
- Reading and processing CSV files.
- Data validation and reconciliation.
- Data manipulation and aggregation.
- Claims cost and utilization calculations.
- Monthly claims analysis.
- Service category analysis.
- PMPM calculations.

These scripts demonstrate how Python can process healthcare claims data and perform actuarial calculations without relying entirely on external libraries.

### 5.2 pandas

**Script 12: `12_pandas_claims_analytics.py`**

Uses pandas for structured data manipulation and healthcare claims analysis.

Applications include:
- Grouping claims by line of business.
- Aggregating incurred and paid claims.
- Calculating average incurred cost per claim.
- Analyzing pending claims.
- Calculating incurred and paid PMPM.
- Summarizing claims financial performance.

### 5.3 NumPy

**Script 13: `13_numpy_claims_statistics.py`**

Uses NumPy for numerical analysis and descriptive statistics.

Demonstrates:
- Numerical calculations.
- Descriptive statistical measures.
- Claims cost analysis by line of business.
- Efficient calculations using numerical arrays.

### 5.4 Matplotlib

**Script 14: `14_matplotlib_claims_trends.py`**

Uses Matplotlib to visualize monthly incurred claims PMPM across Commercial, Medicaid, and Medicare Advantage.

The script:
- Aggregates monthly claims and member months.
- Calculates monthly incurred PMPM.
- Produces a line chart comparing the three lines of business.
- Saves the resulting visualization as a PNG file.

Output: `outputs/matplotlib_monthly_incurred_pmpm.png`

### 5.5 openpyxl

**Script 15: `15_openpyxl_claims_report.py`**

Uses openpyxl to generate a formatted Excel claims analytics report.

The report includes:
- Claim counts.
- Member months.
- Total incurred claims.
- Total paid claims.
- Average incurred cost per claim.
- Incurred PMPM.
- Paid PMPM.
- Pending claims.

The workbook includes formatted headers, number formats, column widths, borders, frozen panes, and autofilters.

Output: `outputs/openpyxl_claims_report.xlsx`

## 6. Data Quality and Validation

Data quality checks were performed to identify potential issues in the synthetic dataset.

Validation checks included:

- Claims without matching member records.
- Enrollment records without matching members.
- Duplicate member-month records.
- Duplicate claim IDs.
- Invalid claim amounts.
- Inconsistent claim statuses.
- Invalid or missing enrollment months.
- Missing or out-of-range service dates.
- Payments occurring before service dates.

The generated dataset passed the implemented data quality checks.

### Claims reconciliation

| Line of Business | Claim Count | Total Incurred Claims |
|---|---:|---:|
| Commercial | 10,227 | $51,374,035.73 |
| Medicaid | 9,979 | $50,290,101.33 |
| Medicare Advantage | 9,794 | $49,021,102.29 |
| **Total** | **30,000** | **$150,685,239.35** |

The Python project also includes validation of key analytical outputs, including claims counts, incurred claims, member months, and generated reporting files.

## 7. Technical Skills Demonstrated

### SQL
- Relational database design.
- Table creation and data validation.
- INNER JOIN and LEFT JOIN.
- Common Table Expressions (CTEs).
- Recursive CTEs.
- Subqueries and aggregate functions.
- GROUP BY and HAVING.
- CASE expressions.
- Date-based calculations.
- Window functions and LAG.
- Claims development triangles.
- Development factor calculations.
- Data reconciliation.

### Python
- Variables, data types, conditional logic, and loops.
- Functions and reusable code.
- File handling and CSV processing.
- Dictionaries, lists, sets, and tuples.
- Data validation and exception handling.
- Data aggregation and manipulation.
- pandas.
- NumPy.
- Matplotlib.
- openpyxl.
- Excel report generation.
- Data visualization.

### Database and Development Tools
- SQLite.
- DB Browser for SQLite.
- Python.
- Git and GitHub.

## 8. Actuarial Applications

The portfolio demonstrates programming and analytical methods relevant to health insurance actuarial work.

| Actuarial Area | Demonstrated Applications |
|---|---|
| Pricing | Claims PMPM, utilization, average cost, and service category cost analysis |
| Valuation | Paid versus incurred claims, development triangles, development factors, and illustrative unpaid claims |
| Cost of Care | Service category spending, monthly claims trends, and utilization analysis |
| Financial Reporting | Claims summaries, Excel reporting, and financial performance metrics |
| Data Analytics | Data validation, reconciliation, aggregation, and visualization |

These methods are relevant to health insurance pricing, Medicaid and Medicare Advantage valuation, commercial health analytics, medical economics, and claims financial reporting.

## 9. Methodological Limitations

The dataset and analytical methods are intended for educational and portfolio demonstration purposes.

Important limitations include:

- The dataset is synthetic and does not represent actual healthcare claims experience.
- The dataset contains 2,000 members and may exhibit greater claims volatility than a larger insurance portfolio.
- Randomly generated claims do not intentionally incorporate realistic seasonality, changes in utilization, or underlying medical cost trends.
- Claims development is projected only through development month 6.
- Pending claims are excluded from the paid claims development triangle.
- Development factors are pooled across the three lines of business rather than independently selected for each line.
- The illustrative unpaid claims calculation is not a production IBNR estimate or a complete ultimate claims liability calculation.
- The project does not constitute a complete health insurance rate development or rating model.

Actual actuarial pricing and valuation work would require additional data, appropriate assumptions, credibility considerations, methodology evaluation, and actuarial judgment.

## 10. Data Disclaimer

All member, enrollment, and claims records are synthetic and were generated specifically for this portfolio project.

No actual member information, patient records, proprietary company data, or confidential information is included.

Results are illustrative and should not be interpreted as actual health plan experience, financial results, pricing recommendations, or production actuarial estimates.

## 11. Project Status

### Completed
- Synthetic healthcare dataset generation.
- SQL database structure and data quality checks.
- SQL claims and utilization analytics.
- SQL paid claims development analysis.
- SQL illustrative unpaid claims calculations.
- SQL methodology and results documentation.
- Python standard-library analytics.
- Python pandas, NumPy, Matplotlib, and openpyxl projects.
- Python analytical output validation.
- Excel claims reporting.
- Monthly claims PMPM visualization.

### Planned / In Development
- R healthcare claims analytics.
- SAS healthcare claims analytics.
- VBA actuarial reporting automation.

## 12. Project Objective

The objective is to demonstrate the practical application of programming and analytical tools to healthcare actuarial problems.

Rather than focusing exclusively on programming syntax, the portfolio emphasizes the ability to:

1. Identify a relevant healthcare actuarial business question.
2. Process and validate healthcare claims and enrollment data.
3. Apply appropriate analytical calculations and methodologies.
4. Reconcile and validate results.
5. Interpret outputs in an actuarial business context.
6. Communicate findings through structured reports and visualizations.

The portfolio is designed to demonstrate technical development and analytical problem-solving relevant to health actuarial pricing, valuation, and cost-of-care roles across Medicaid, Medicare Advantage, and Commercial insurance.
