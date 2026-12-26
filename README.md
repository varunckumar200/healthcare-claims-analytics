# Healthcare Claims Analytics

## Project Overview

This portfolio project demonstrates programming and healthcare actuarial analytics using synthetic health insurance data.

The project focuses on SQL, Python, SAS, R, and VBA applications relevant to health insurance pricing, valuation, claims analysis, and medical cost analytics.

The dataset covers three lines of business:

- Commercial
- Medicaid
- Medicare Advantage

The synthetic dataset represents calendar year 2025 and includes:

- 2,000 members
- 24,000 monthly enrollment records
- 30,000 healthcare claims

## Repository Structure

```text
healthcare-claims-analytics/
│
├── data/
│   ├── members.csv
│   ├── member_enrollment.csv
│   └── claims.csv
│
├── Python/
│   └── 01_generate_synthetic_data.py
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
└── README.md
```

## Dataset Description

The project uses three synthetic CSV datasets.

| Dataset | Records | Description |
|---|---:|---|
| members.csv | 2,000 | Member-level information |
| member_enrollment.csv | 24,000 | Monthly enrollment records |
| claims.csv | 30,000 | Healthcare claims |

The datasets cover Commercial, Medicaid, and Medicare Advantage business.

## SQL Analysis

The SQL component demonstrates healthcare actuarial analytics using SQLite.

Analyses include:

- Claims incurred by line of business
- Claims PMPM (per member per month)
- Claims utilization per 1,000 member months
- Average claim cost by service category
- Service category share of total incurred claims
- Monthly claims trends
- Monthly claims PMPM
- Paid versus incurred claims analysis
- Paid claims development triangles
- Cumulative paid percentages
- Arithmetic average development factors
- Volume-weighted development factors
- Cumulative development factors
- Illustrative unpaid claims estimates

Detailed SQL methodology, results, assumptions, and limitations are documented in the [SQL README](SQL/README.md).

## Python

Python is used to generate the synthetic healthcare insurance datasets used throughout this project.

### Data Generation

The script `Python/01_generate_synthetic_data.py` generates:

- `members.csv` – 2,000 member records
- `member_enrollment.csv` – 24,000 monthly enrollment records
- `claims.csv` – 30,000 healthcare claims

The script uses Python's standard libraries and a fixed random seed to ensure reproducible results.

### How to Run

From the repository's root directory, execute:

```bash
python Python/01_generate_synthetic_data.py
```

The script automatically creates the `data` directory if needed and exports all three CSV files into it.

No external Python packages are required.

## SAS, R, and VBA

Additional programming language components are planned to demonstrate applications in healthcare actuarial analytics, claims analysis, pricing, and valuation.

- SAS (planned)
- R (planned)
- VBA (planned)

## Actuarial Applications

The project demonstrates analytical techniques relevant to:

- Health insurance claims analysis
- Medicaid and Medicare Advantage valuation
- Commercial health insurance analytics
- Claims cost and utilization analysis
- Medical economics
- Pricing and rate development
- Claims reserving and unpaid claims estimation
- Financial and actuarial reporting

## Tools and Technologies

- SQL
- SQLite
- Python
- SAS (planned)
- R (planned)
- VBA (planned)
- GitHub

## Population Size and Claims Volatility

The project uses a synthetic dataset containing 2,000 members, 24,000 monthly enrollment records, and 30,000 claims across Commercial, Medicaid, and Medicare Advantage lines of business.

The relatively small population may result in greater claims volatility than would typically be observed in a larger insurance portfolio. Individual high-cost or late-developing claims may have a disproportionate impact on incurred claims, PMPM, paid-versus-incurred comparisons, and claims development patterns.

Observed changes in claims costs may reflect random variation or payment timing rather than genuine changes in utilization or underlying medical cost trends.

These limitations apply across the project's analytical components. The results are intended to demonstrate programming, data analysis, and actuarial methodologies rather than establish credible production-level pricing or reserve estimates.

## Data Disclaimer

All data used in this project is synthetic and generated for educational and portfolio demonstration purposes.

No actual member information, healthcare claims, proprietary company data, or confidential information is included.

The claims development and unpaid claims estimates are illustrative and should not be interpreted as production actuarial reserve estimates.

## Project Status

Completed:

- Synthetic healthcare dataset generation
- Python data generation script
- SQL database structure
- SQL data quality checks
- SQL claims and utilization analyses
- SQL paid claims development analysis
- SQL illustrative unpaid claims estimates
- SQL methodology and results documentation
- GitHub repository publication

In development:

- Additional Python analytics
- SAS analytics
- R analytics
- VBA automation
