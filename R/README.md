# R Healthcare Claims Analytics

## Project Overview

This project uses R to perform healthcare claims analytics and statistical analysis across Commercial, Medicaid, and Medicare Advantage lines of business.

The project demonstrates data importing, data validation, claims analysis, healthcare cost and utilization analysis, statistical modeling, hypothesis testing, sensitivity analysis, and data visualization.

The analyses demonstrate applications relevant to health actuarial pricing, claims valuation, and cost of care (CoC).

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

## R Scripts

| Script | Description |
|---|---|
| `01_healthcare_claims_analysis.R` | Imports and validates synthetic healthcare claims data, performs claims analytics and statistical modeling, evaluates claims severity distributions, conducts hypothesis testing, performs sensitivity analysis, and generates analytical outputs. |

## Statistical and Actuarial Analyses

### Claims Analytics and Cost of Care

- Calculates claims frequency and average claim severity by line of business.
- Analyzes incurred claims and incurred PMPM.
- Evaluates claims frequency per 1,000 member months.
- Examines monthly incurred PMPM trends.
- Analyzes service-category spending and PMPM.

### Statistical Modeling

- Applies Poisson regression to analyze claims frequency.
- Examines potential differences in claims frequency across lines of business and states.
- Evaluates claim severity distributions through exploratory statistical analysis.
- Uses quantile-quantile (Q-Q) plots to compare observed claim severity with a theoretical uniform distribution.

### Hypothesis Testing

- Performs permutation-based ANOVA to evaluate potential differences in average claim severity across lines of business and states.
- Uses 9,999 permutations to assess statistical significance.
- Evaluates whether observed differences provide sufficient evidence to reject the null hypothesis.

### Frequency and Severity Sensitivity Analysis

Evaluates the impact of changes in claims frequency and severity on incurred PMPM.

The analysis considers independent increases in frequency and severity, as well as combined increases, to illustrate their effects on healthcare costs.

## Key Analytical Results

### Claims Reconciliation

The R analyses use the same synthetic claims dataset as the SQL and Python projects:

| Line of Business | Claims | Incurred Claims |
|---|---:|---:|
| Commercial | 10,227 | $51,374,035.73 |
| Medicaid | 9,979 | $50,290,101.33 |
| Medicare Advantage | 9,794 | $49,021,102.29 |
| **Total** | **30,000** | **$150,685,239.35** |

### Claims Frequency and Severity

| Line of Business | Average Claim Severity | Claims per 1,000 Member Months |
|---|---:|---:|
| Commercial | $5,023 | 1,257 |
| Medicaid | $5,040 | 1,262 |
| Medicare Advantage | $5,005 | 1,231 |

These metrics provide an illustrative comparison of claims frequency and severity across the three lines of business.

### Statistical Modeling Results

The Poisson regression analysis did not identify statistically significant differences in claims frequency across lines of business and states at the 5% significance level.

The permutation ANOVA results for claim severity were:

| Comparison | F-Statistic | P-Value |
|---|---:|---:|
| Line of business | 0.3539 | 0.7068 |
| State | 1.1567 | 0.3266 |

The results do not provide sufficient evidence to reject the null hypotheses of equal average claim severity across the evaluated groups at the 5% significance level.

### Frequency and Severity Sensitivity

The sensitivity analysis demonstrates the combined impact of changes in claims frequency and severity on incurred PMPM.

| Scenario | Frequency Change | Severity Change | Incurred PMPM Change |
|---|---:|---:|---:|
| Frequency increase | +5% | — | +5.00% |
| Severity increase | — | +5% | +5.00% |
| Combined increase | +5% | +5% | +10.25% |
| Combined increase | +10% | +10% | +21.00% |

These results illustrate the multiplicative relationship between claims frequency and average claim severity.

## Actuarial Applications

### Pricing

- Analyze claims frequency and average severity.
- Evaluate incurred PMPM across lines of business.
- Examine service-category spending and healthcare cost patterns.
- Assess the sensitivity of healthcare costs to changes in frequency and severity.
- Apply statistical modeling to investigate potential differences in claims experience.

### Claims Valuation

- Examine incurred claims and paid claims.
- Evaluate claims data quality and consistency.
- Analyze claims experience across lines of business and states.

### Cost of Care

- Monitor monthly incurred PMPM.
- Analyze service-category spending.
- Evaluate claims frequency and severity as potential cost drivers.
- Use statistical analysis to investigate differences in healthcare claims experience.

## Tools and R Packages

- R
- RStudio
- `readr` — Data importing.
- `dplyr` — Data manipulation and aggregation.
- `tidyr` — Data organization and transformation.
- `ggplot2` — Data visualization.
- `lubridate` — Date manipulation.
- `moments` — Statistical distribution analysis.

## Outputs

The project generates visualizations and analytical outputs in the `outputs/R/` directory.

| Output | Description |
|---|---|
| `r_claim_severity_distribution.png` | Visualizes the distribution of claim severity. |
| `r_frequency_severity_sensitivity.csv` | Contains frequency and severity sensitivity analysis results. |
| `r_frequency_severity_sensitivity.png` | Visualizes the sensitivity of incurred PMPM to changes in frequency and severity. |
| `r_monthly_incurred_pmpm.png` | Displays monthly incurred PMPM trends. |
| `r_service_category_pmpm.png` | Displays incurred PMPM by service category. |
| `r_uniform_claim_severity_qq.png` | Compares claim severity observations with a theoretical uniform distribution using a Q-Q plot. |

## Validation and Limitations

The analysis includes data quality checks for duplicate records, missing values, unmatched member identifiers, invalid claim amounts, and enrollment consistency.

The dataset is intentionally small, with 2,000 members and 30,000 claims. Individual large or late-developing claims may materially affect incurred PMPM, claims frequency, and average severity. Observed differences may reflect individual claim volatility rather than underlying healthcare cost patterns.

The statistical models use synthetic data and are intended for illustrative purposes. The Poisson regression is an in-sample analysis and does not represent an independently validated predictive model.

The claim severity distribution analysis is exploratory. The Q-Q plot compares observed claim severity with a theoretical uniform distribution but does not constitute a formal goodness-of-fit test.

The permutation ANOVA evaluates differences in average claim severity across groups. Failure to reject a null hypothesis does not establish that the underlying groups are identical.

The frequency and severity sensitivity analysis illustrates hypothetical changes in incurred PMPM and does not represent an actual pricing recommendation.

Additional enhancements could include larger datasets, additional rating variables, claims development integration, PMPM decomposition into utilization, unit cost, and service mix, credibility analysis, risk adjustment, and more advanced predictive modeling.

## Disclaimer

This is an independent educational portfolio project using synthetic data. It does not contain actual member information, employer data, or confidential healthcare claims information. The results are illustrative and should not be used for actual pricing, financial reporting, or reserve setting.
