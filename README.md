# Healthcare Claims Analytics

## Project Overview

This project demonstrates healthcare claims analytics and selected health actuarial techniques using SQL and Python. The analysis uses synthetic health insurance data across three lines of business:

- Commercial
- Medicaid
- Medicare Advantage

The project focuses on analytical techniques relevant to health actuarial **pricing, claims valuation, and cost of care**, including:

- Claims data generation, processing, and validation
- Medical cost and utilization analysis
- Per Member Per Month (PMPM) calculations
- Service category cost analysis
- Monthly claims trends
- Paid versus incurred claims analysis
- Paid claims development
- Claims development factors
- Illustrative unpaid claims estimation
- Statistical analysis and data visualization
- Automated Excel reporting

The objective is to demonstrate how SQL and Python can be applied to healthcare claims data to support actuarial analysis and business decision-making.

## Dataset Overview

The project uses a reproducible synthetic healthcare claims dataset generated using Python.

| Dataset component | Records |
|---|---:|
| Members | 2,000 |
| Member enrollment records | 24,000 |
| Claims | 30,000 |
| Calendar period | January–December 2025 |
| Lines of business | 3 |
| States | 8 |

### Source Data

The project uses three primary CSV files:

| File | Description |
|---|---|
| `members.csv` | Member identifiers, lines of business, and states. |
| `member_enrollment.csv` | Monthly enrollment records and member months. |
| `claims.csv` | Claim identifiers, service and paid dates, service categories, incurred and paid amounts, and claim statuses. |

All data are synthetic and contain no actual member or patient information.

## Repository Structure

```text
healthcare-claims-analytics/
│
├── data/
│   ├── members.csv
│   ├── member_enrollment.csv
│   └── claims.csv
│
├── SQL/
│   ├── scripts/
│   └── README.md
│
├── Python/
│   ├── 01_generate_synthetic_data.py
│   ├── 02_data_validation.py
│   ├── 03_claims_analytics.py
│   ├── 04_monthly_claims_trends.py
│   ├── 05_monthly_service_category_analysis.py
│   ├── 06_service_category_pmpm.py
│   ├── 07_paid_claims_development.py
│   ├── 08_arithmetic_average_development_factors.py
│   ├── 09_volume_weighted_development_factors.py
│   ├── 10_cumulative_development_factors.py
│   ├── 11_illustrative_unpaid_claims.py
│   ├── 12_pandas_claims_analytics.py
│   ├── 13_numpy_claims_statistics.py
│   ├── 14_matplotlib_claims_trends.py
│   ├── 15_openpyxl_claims_report.py
│   └── README.md
│
├── outputs/
│
└── README.md
```

## SQL Analysis

The SQL component uses SQLite to demonstrate healthcare claims data processing, aggregation, and actuarial analysis.

### Claims Analytics and Cost of Care

The SQL scripts include:

- Claims PMPM by line of business
- Claims utilization per 1,000 member months
- Average incurred claim cost by service category
- Service category share of total incurred claims
- Monthly claims trends
- Monthly incurred PMPM
- Paid versus incurred claims comparisons

These analyses help evaluate medical cost patterns, utilization, and differences across lines of business.

### Claims Valuation and Development

The SQL component also demonstrates foundational claims valuation techniques:

- Paid claims development by development month
- Cumulative paid claim percentages
- Arithmetic-average development factors
- Volume-weighted development factors
- Cumulative development factors
- Illustrative unpaid claims estimates

The illustrative unpaid claims analysis uses a December 31, 2025 valuation date and historical paid claims development patterns.

The development analysis uses a limited historical dataset and illustrative assumptions. It is intended to demonstrate the mechanics of claims development rather than establish production reserve estimates.

For additional details on the SQL methodology and individual scripts, see [`SQL/README.md`](SQL/README.md).

## Python Analysis

The Python component demonstrates data generation, validation, claims analytics, valuation calculations, statistical analysis, visualization, and automated reporting.

### Python Standard Library

The first 11 scripts demonstrate general Python programming and data processing:

- Synthetic healthcare claims data generation
- Data quality validation
- Claims financial and utilization analysis
- Monthly claims trends
- Service category analysis
- Service category PMPM calculations
- Paid claims development
- Arithmetic-average development factors
- Volume-weighted development factors
- Cumulative development factors
- Illustrative unpaid claims estimation

### Python Libraries

The project also demonstrates four commonly used Python libraries:

| Library | Application |
|---|---|
| pandas | DataFrame-based claims processing, grouping, and financial analysis. |
| NumPy | Numerical calculations and descriptive statistics. |
| Matplotlib | Monthly incurred PMPM trend visualization. |
| openpyxl | Automated generation and formatting of Excel claims reports. |

The Python component uses these tools to demonstrate how claims data can be processed, analyzed, visualized, and transformed into reporting outputs.

For individual script descriptions, methodology, and additional details, see [`Python/README.md`](Python/README.md).

## Key Claims Reconciliation Results

The synthetic claims dataset contains 30,000 claims with total incurred claims of $150.7 million.

| Line of business | Claim count | Incurred claims |
|---|---:|---:|
| Commercial | 10,227 | $51,374,035.73 |
| Medicaid | 9,979 | $50,290,101.33 |
| Medicare Advantage | 9,794 | $49,021,102.29 |
| **Total** | **30,000** | **$150,685,239.35** |

These totals are used as reconciliation benchmarks across the claims analytics and reporting scripts.

## Illustrative Unpaid Claims Results

The SQL unpaid claims analysis applies cumulative development factors to estimate unpaid claims as of the December 31, 2025 valuation date.

| Line of business | Illustrative unpaid claims |
|---|---:|
| Commercial | $11,470,412.47 |
| Medicaid | $13,664,438.91 |
| Medicare Advantage | $13,351,769.81 |
| **Total** | **$38,486,621.19** |

These results are illustrative outputs based on the synthetic dataset and selected development assumptions. They are not production reserve estimates.

## Actuarial Applications

The project demonstrates analytical techniques relevant to several areas of health actuarial work.

### Pricing

- Evaluate historical incurred PMPM and average claim costs.
- Compare claims experience across Commercial, Medicaid, and Medicare Advantage.
- Examine service category spending and utilization patterns.
- Identify potential medical cost drivers for further pricing investigation.
- Evaluate differences in historical claims experience across lines of business.

### Claims Valuation

- Analyze paid claims development patterns.
- Calculate arithmetic-average and volume-weighted development factors.
- Calculate cumulative development factors.
- Apply development factors to estimate illustrative unpaid claims.
- Evaluate the potential impact of claims reporting and payment patterns on observed results.

### Cost of Care and Medical Economics

- Analyze monthly incurred claims and PMPM trends.
- Examine service category spending and cost distribution.
- Compare utilization and claims experience across lines of business.
- Identify areas for additional investigation into medical cost trends and drivers.

## Validation and Quality Checks

The project incorporates validation and reconciliation checks, including:

- Record count verification
- Duplicate record checks
- Missing or invalid data checks
- Member and claims relationship checks
- Enrollment and member month validation
- Service date and paid date checks
- Claims amount and status validation
- Reconciliation of total claims and incurred amounts
- Independent verification of generated Excel reporting outputs

These checks help ensure that the analytical outputs are consistent with the underlying synthetic dataset.

## Limitations and Assumptions

- **Synthetic data:** All data are artificially generated for educational and portfolio demonstration purposes and do not represent actual health insurance claims experience.
- **Limited membership and claims volume:** The dataset contains only 2,000 members and 30,000 claims. In a relatively small population, a single large or late-developing claim can materially affect incurred PMPM, paid-to-incurred differences, and claims development patterns. Apparent changes in PMPM or utilization may reflect individual claim volatility rather than an underlying change in healthcare costs or utilization trends. Larger and more credible experience would be needed to distinguish genuine trends from random variation.
- **Illustrative development factors:** Claims development factors are calculated using limited synthetic experience and should not be interpreted as production actuarial assumptions.
- **Limited development period:** The illustrative unpaid claims analysis uses selected development periods and assumptions rather than a comprehensive evaluation of all possible claims development patterns.
- **No production reserve certification:** The unpaid claims estimates are demonstrations of development methodology, not actuarial reserve recommendations or financial reporting conclusions.
- **No complete rate development:** The pricing-related analyses examine historical claims costs and utilization but do not constitute a complete health insurance rate development or filing.
- **Limited PMPM decomposition:** Monthly incurred PMPM trends are not fully decomposed into utilization, unit cost, and service mix. Additional analysis of these components would help identify the underlying drivers of healthcare cost changes.
- **Limited claims completion analysis:** The analysis does not explicitly quantify the estimated versus developed portion of the latest month's incurred claims. Further claims run-out analysis would help assess the maturity and uncertainty of recent PMPM trends.
- **Development methodology sensitivity:** Arithmetic-average and volume-weighted development factors produce different estimates, particularly for the newest development age. Neither methodology is established as universally superior, and the choice of development approach can affect estimated unpaid claims.

## Tools and Technologies

- SQL
- SQLite
- Python
- pandas
- NumPy
- Matplotlib
- openpyxl
- CSV data processing
- Excel reporting

## Future Enhancements

Potential future extensions include:

- R-based statistical and healthcare claims analysis
- SAS-based claims processing and actuarial reporting
- VBA-based Excel reporting automation
- Additional pricing and medical cost trend analysis
- Expanded claims valuation and sensitivity analysis

## Disclaimer

This is an independent learning and portfolio project. It demonstrates SQL, Python, and selected health actuarial analytical techniques using synthetic data. It does not represent production work performed for a prior employer and should not be used for actual insurance pricing, financial reporting, or reserve setting.
