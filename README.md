# Healthcare Claims Analytics

A healthcare actuarial analytics portfolio demonstrating SQL, Python, SAS, R, and VBA through applications to health insurance claims analysis, actuarial valuation, pricing, and medical cost analysis.

## Project Overview

This project uses synthetic health insurance data to demonstrate programming, data analysis, and actuarial techniques across three lines of business:

- Commercial
- Medicaid
- Medicare Advantage

The dataset represents calendar year 2025 and includes:

- 2,000 members
- 24,000 monthly enrollment records
- 30,000 healthcare claims

The project is designed to demonstrate practical analytical skills relevant to health actuarial roles, including claims reporting, utilization analysis, medical cost analysis, paid claims development, and illustrative unpaid claims estimation.

## Repository Structure

```text
healthcare-claims-analytics/
│
├── SQL/
│   ├── README.md
│   └── scripts/
│       ├── 01_create_tables.sql
│       ├── 02_data_quality_checks.sql
│       ├── ...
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

## Dataset

All datasets are synthetically generated using Python. They contain no real member information, protected health information, or proprietary insurance data.

| File | Description | Records |
|---|---|---:|
| `members.csv` | Member demographic and line-of-business information | 2,000 |
| `member_enrollment.csv` | Monthly member enrollment records | 24,000 |
| `claims.csv` | Healthcare claims and payment information | 30,000 |

The Python data-generation script uses a fixed random seed to support reproducibility.

## SQL Analysis

The SQL component includes 15 scripts covering:

- Relational database design and table creation
- Data quality checks and validation
- Claims PMPM by line of business
- Claims utilization per 1,000 member months
- Average claim cost and service-category cost distribution
- Monthly claims trends and PMPM
- Paid versus incurred claims analysis
- Paid claims development triangles
- Cumulative paid percentages
- Arithmetic and volume-weighted development factors
- Cumulative development factors
- Illustrative unpaid claims projections

See the [SQL README](SQL/README.md) for detailed methodology, results, assumptions, and limitations.

## Python, SAS, R, and VBA

Additional components are planned to demonstrate healthcare claims data generation, analysis, reporting, and actuarial applications using multiple programming languages.

The Python data-generation script is included in this repository.

## Actuarial Applications

The project demonstrates analytical techniques relevant to:

- Medicaid, Medicare Advantage, and Commercial health insurance
- Claims experience analysis
- Medical cost and utilization reporting
- Pricing and rating analysis
- Paid claims development
- Reserve and unpaid claims analysis
- Data quality validation and reconciliation

## Tools and Technologies

- SQL
- SQLite
- DB Browser for SQLite
- Python
- SAS (planned)
- R (planned)
- VBA (planned)
- GitHub

## Data Disclaimer

All data and results are synthetic and illustrative. They do not represent actual health plan experience, pricing assumptions, financial results, or production actuarial reserves.

## Project Status

The SQL component, synthetic dataset generation, data validation, and supporting documentation have been completed. Additional programming-language components are in development.
