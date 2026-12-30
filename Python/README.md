# Python Healthcare Claims Analytics

## Project Overview

This project uses Python to perform healthcare claims analytics across Commercial, Medicaid, and Medicare Advantage lines of business.

The project demonstrates Python programming, data validation, claims analysis, healthcare cost and utilization analysis, claims development, illustrative unpaid claims estimation, data visualization, and automated Excel reporting.

The analyses are designed to demonstrate applications relevant to health actuarial pricing, claims valuation, and cost of care (CoC).

All data is synthetic and intended for educational and portfolio demonstration purposes.

## Dataset Overview

The project uses a synthetic healthcare dataset covering calendar year 2025.

| Dataset | Records |
|---|---:|
| Members | 2,000 |
| Member enrollment records | 24,000 |
| Claims | 30,000 |

The dataset includes three lines of business:

- Commercial
- Medicaid
- Medicare Advantage

It also includes eight states, monthly enrollment records, claim service dates, paid dates, service categories, incurred amounts, paid amounts, and claim statuses.

### Source Data Files

- `members.csv`
- `member_enrollment.csv`
- `claims.csv`

These files are located in the repository's `data/` directory.

## Python Scripts

### 1. Data Generation and Validation

| Script | Description |
|---|---|
| `01_generate_synthetic_data.py` | Generates synthetic member, enrollment, and claims datasets. |
| `02_data_validation.py` | Performs data quality checks, including duplicate records, missing or invalid values, enrollment validation, and date checks. |

### 2. Claims Analytics and Cost of Care

| Script | Description |
|---|---|
| `03_claims_analytics.py` | Calculates claims metrics by line of business, including claim counts, incurred claims, paid claims, and average claim costs. |
| `04_monthly_claims_trends.py` | Analyzes monthly claims trends across lines of business. |
| `05_monthly_service_category_analysis.py` | Examines monthly claims activity by service category. |
| `06_service_category_pmpm.py` | Calculates service-category incurred PMPM using member months. |

### 3. Claims Valuation and Development

| Script | Description |
|---|---|
| `07_paid_claims_development.py` | Organizes paid claims into development periods for claims development analysis. |
| `08_arithmetic_average_development_factors.py` | Calculates arithmetic-average development factors. |
| `09_volume_weighted_development_factors.py` | Calculates volume-weighted development factors using cumulative paid claim dollars as weights. |
| `10_cumulative_development_factors.py` | Calculates cumulative development factors. |
| `11_illustrative_unpaid_claims.py` | Applies development factors to estimate illustrative unpaid claims. |

### 4. Python Libraries

| Script | Library | Description |
|---|---|---|
| `12_pandas_claims_analytics.py` | pandas | Uses DataFrames to organize, aggregate, and analyze claims and enrollment data. |
| `13_numpy_claims_statistics.py` | NumPy | Performs numerical calculations and statistical summaries of claims data. |
| `14_matplotlib_claims_trends.py` | Matplotlib | Creates a visualization of monthly incurred PMPM trends by line of business. |
| `15_openpyxl_claims_report.py` | openpyxl | Generates a formatted Excel claims analytics report programmatically. |

## Key Analytical Results

### Claims Reconciliation

The Python analyses reconcile to the following synthetic dataset totals:

| Line of Business | Claims | Incurred Claims |
|---|---:|---:|
| Commercial | 10,227 | $51,374,035.73 |
| Medicaid | 9,979 | $50,290,101.33 |
| Medicare Advantage | 9,794 | $49,021,102.29 |
| **Total** | **30,000** | **$150,685,239.35** |

### Illustrative Unpaid Claims Estimates

Using the project's development methodology and a valuation date of December 31, 2025:

| Line of Business | Illustrative Unpaid Claims |
|---|---:|
| Commercial | $11,470,412.47 |
| Medicaid | $13,664,438.91 |
| Medicare Advantage | $13,351,769.81 |
| **Total** | **$38,486,621.19** |

These are illustrative estimates based on synthetic experience, not production reserve recommendations.

### Development Methodology Sensitivity

Both arithmetic-average and volume-weighted development factors were evaluated to assess the sensitivity of claims development estimates to the selected averaging methodology.

The least mature development interval produced an arithmetic-average factor of 8.0280 compared with a volume-weighted factor of 7.4004. When these respective methods are applied across all development intervals, the resulting cumulative development factors at development month 0 are approximately 42.41 and 39.00, respectively. Differences were substantially smaller at more mature development ages.

This comparison demonstrates how development-factor selection can influence estimated unpaid claims, particularly for less mature claims experience.

## Actuarial Applications

### Pricing

- Analyze incurred PMPM across lines of business.
- Evaluate average claim costs and service-category spending.
- Examine monthly cost and utilization patterns.
- Identify potential cost drivers that could inform pricing and rate development.

### Claims Valuation

- Compare paid and incurred claims.
- Analyze claims development patterns.
- Calculate arithmetic-average and volume-weighted development factors.
- Estimate illustrative unpaid claims using cumulative development factors.

### Cost of Care

- Analyze spending by service category.
- Monitor monthly incurred PMPM.
- Compare claims experience across Commercial, Medicaid, and Medicare Advantage.
- Identify areas for further investigation into healthcare cost trends.

## Validation and Limitations

The scripts include validation checks and reconciliation against expected dataset totals.

The dataset is intentionally small, with 2,000 members and 30,000 claims. Individual large or late-developing claims may materially affect incurred PMPM, paid-to-incurred differences, and development patterns. Observed changes may reflect individual claim volatility rather than underlying healthcare cost trends.

The claims development analysis uses a valuation date of December 31, 2025, and projects development through month 6. Pending claims are excluded from the paid claims development triangle. Development factors are pooled across lines of business rather than independently selected for each line of business.

The arithmetic-average and volume-weighted development methodologies are both evaluated. The volume-weighted methodology uses cumulative paid claim dollars as weights. Neither methodology is established as inherently more accurate by this illustrative analysis.

The unpaid claims estimates represent additional future paid amounts relative to payments observed at the valuation date. They are not a complete incurred ultimate or IBNR calculation, and the development estimates are not incorporated into the monthly incurred PMPM analysis to produce completion-adjusted PMPM.

The project also has opportunities to strengthen the connection between claims development and healthcare cost trends. Monthly incurred PMPM is not fully decomposed into utilization, unit cost, and service mix, limiting the ability to isolate the underlying drivers of cost changes. Additionally, the analysis does not explicitly quantify the estimated versus developed portion of the latest month's incurred claims.

Additional enhancements could include larger datasets, additional rating variables, PMPM decomposition, claims completion analysis, completion-adjusted PMPM trends, risk adjustment, credibility analysis, and more advanced statistical modeling.

## Outputs

The project generates analytical outputs, including:

- `outputs/matplotlib_monthly_incurred_pmpm.png` — Monthly incurred PMPM visualization by line of business.
- `outputs/openpyxl_claims_report.xlsx` — Formatted Excel claims analytics report generated programmatically using Python.

## Disclaimer

This is an independent educational portfolio project using synthetic data. It does not contain actual member information, employer data, or confidential healthcare claims information. The results are illustrative and should not be used for actual pricing, financial reporting, or reserve setting.
