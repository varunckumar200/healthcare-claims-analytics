
# Project: Healthcare Claims Analytics
# File: 11_illustrative_unpaid_claims.py
# Purpose: Estimate illustrative unpaid claims development
#          through development month 6.
# Author: Varun Kumar

import csv
from collections import defaultdict
from datetime import datetime, date
from pathlib import Path


# --------------------------------------------------
# 1. Define project directories and valuation date
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "outputs"

CLAIMS_FILE = DATA_DIR / "claims.csv"
MEMBERS_FILE = DATA_DIR / "members.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "illustrative_unpaid_claims.csv"

VALUATION_DATE = date(2025, 12, 31)

TRAINING_START = date(2025, 1, 1)
TRAINING_END = date(2025, 7, 1)

TARGET_START = date(2025, 7, 1)
TARGET_END = date(2026, 1, 1)

MAX_DEVELOPMENT_MONTH = 6


# --------------------------------------------------
# 2. Define helper functions
# --------------------------------------------------

def calculate_development_month(service_date, paid_date):
    return (
        (paid_date.year - service_date.year) * 12
        + paid_date.month - service_date.month
    )


def calculate_valuation_development_month(service_date):
    return (
        (VALUATION_DATE.year - service_date.year) * 12
        + VALUATION_DATE.month - service_date.month
    )


# --------------------------------------------------
# 3. Load member line-of-business information
# --------------------------------------------------

member_lob = {}

with open(MEMBERS_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        member_lob[row["member_id"]] = row["line_of_business"]


# --------------------------------------------------
# 4. Load claims and identify training cohorts
# --------------------------------------------------

training_monthly_paid = defaultdict(float)
training_cohorts = set()

target_cohorts = defaultdict(
    lambda: {
        "total_claims": 0,
        "cumulative_paid": 0.0
    }
)

with open(CLAIMS_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:

        service_date = datetime.strptime(
            row["service_date"], "%Y-%m-%d"
        ).date()

        paid_date_text = row["paid_date"].strip()

        paid_date = (
            datetime.strptime(
                paid_date_text, "%Y-%m-%d"
            ).date()
            if paid_date_text
            else None
        )

        paid_amount = float(row["paid_amount"])

        # Identify January-June training cohorts.
        if TRAINING_START <= service_date < TRAINING_END:

            service_month = service_date.strftime("%Y-%m")

            training_cohorts.add(service_month)

            if (
                paid_date is not None
                and paid_date <= VALUATION_DATE
            ):

                development_month = calculate_development_month(
                    service_date, paid_date
                )

                if development_month < 0:
                    raise ValueError(
                        f"Invalid development month for claim "
                        f"{row['claim_id']}"
                    )

                training_monthly_paid[
                    (service_month, development_month)
                ] += paid_amount

        # Identify July-December target cohorts.
        elif TARGET_START <= service_date < TARGET_END:

            line_of_business = member_lob[row["member_id"]]

            service_month = service_date.strftime("%Y-%m")

            observed_development_month = (
                calculate_valuation_development_month(service_date)
            )

            key = (
                line_of_business,
                service_month,
                observed_development_month
            )

            target_cohorts[key]["total_claims"] += 1

            if (
                paid_date is not None
                and paid_date <= VALUATION_DATE
            ):
                target_cohorts[key]["cumulative_paid"] += paid_amount


# --------------------------------------------------
# 5. Create complete training development grid
# --------------------------------------------------

training_cumulative = {}

for service_month in sorted(training_cohorts):

    running_total = 0.0

    for development_month in range(
        MAX_DEVELOPMENT_MONTH + 1
    ):

        monthly_paid = training_monthly_paid.get(
            (service_month, development_month), 0.0
        )

        running_total += monthly_paid

        training_cumulative[
            (service_month, development_month)
        ] = running_total


# --------------------------------------------------
# 6. Calculate volume-weighted age-to-age factors
# --------------------------------------------------

factor_numerators = defaultdict(float)
factor_denominators = defaultdict(float)

for service_month in sorted(training_cohorts):

    for development_month in range(MAX_DEVELOPMENT_MONTH):

        current_cumulative_paid = training_cumulative[
            (service_month, development_month)
        ]

        next_cumulative_paid = training_cumulative[
            (service_month, development_month + 1)
        ]

        factor_numerators[development_month] += (
            next_cumulative_paid
        )

        factor_denominators[development_month] += (
            current_cumulative_paid
        )


age_to_age_factors = {}

for development_month in range(MAX_DEVELOPMENT_MONTH):

    denominator = factor_denominators[development_month]

    if denominator <= 0:
        raise ValueError(
            f"Invalid training denominator for development "
            f"month {development_month}"
        )

    age_to_age_factors[development_month] = (
        factor_numerators[development_month] / denominator
    )


# --------------------------------------------------
# 7. Calculate cumulative remaining development factors
# --------------------------------------------------

remaining_factors = {
    MAX_DEVELOPMENT_MONTH: 1.0
}

for development_month in range(
    MAX_DEVELOPMENT_MONTH - 1, -1, -1
):

    remaining_factors[development_month] = (
        age_to_age_factors[development_month]
        * remaining_factors[development_month + 1]
    )


# --------------------------------------------------
# 8. Estimate unpaid development for target cohorts
# --------------------------------------------------

results = []

for key in sorted(target_cohorts):

    line_of_business, service_month, observed_month = key

    cohort = target_cohorts[key]

    if observed_month not in remaining_factors:
        raise ValueError(
            f"No remaining development factor for "
            f"{service_month}, development month {observed_month}"
        )

    cumulative_paid = cohort["cumulative_paid"]

    remaining_factor = remaining_factors[observed_month]

    projected_paid = cumulative_paid * remaining_factor

    illustrative_unpaid = projected_paid - cumulative_paid

    results.append({
        "line_of_business": line_of_business,
        "service_month": service_month,
        "total_claims": cohort["total_claims"],
        "observed_development_month": observed_month,
        "cumulative_paid_as_of_valuation": round(
            cumulative_paid, 2
        ),
        "remaining_development_factor": round(
            remaining_factor, 4
        ),
        "projected_paid_at_month_6": round(
            projected_paid, 2
        ),
        "illustrative_unpaid_development": round(
            illustrative_unpaid, 2
        )
    })


# --------------------------------------------------
# 9. Export illustrative unpaid claims estimates
# --------------------------------------------------

fieldnames = [
    "line_of_business",
    "service_month",
    "total_claims",
    "observed_development_month",
    "cumulative_paid_as_of_valuation",
    "remaining_development_factor",
    "projected_paid_at_month_6",
    "illustrative_unpaid_development"
]

with open(
    OUTPUT_FILE, "w", newline="", encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file, fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(results)


# --------------------------------------------------
# 10. Display results and validation
# --------------------------------------------------

print("=" * 90)
print("ILLUSTRATIVE UNPAID CLAIMS DEVELOPMENT THROUGH MONTH 6")
print("=" * 90)

print(f"Valuation Date: {VALUATION_DATE}")
print("Training Cohorts: January-June 2025")
print("Projection Cohorts: July-December 2025")

print()

print(
    f"{'Line of Business':<22}"
    f"{'Service Month':<16}"
    f"{'Observed Month':<18}"
    f"{'Unpaid Development':>22}"
)

print("-" * 78)

for row in results:

    print(
        f"{row['line_of_business']:<22}"
        f"{row['service_month']:<16}"
        f"{row['observed_development_month']:<18}"
        f"${row['illustrative_unpaid_development']:>20,.2f}"
    )


# --------------------------------------------------
# 11. Summarize results by line of business
# --------------------------------------------------

lob_totals = defaultdict(float)

for row in results:

    lob_totals[row["line_of_business"]] += (
        row["illustrative_unpaid_development"]
    )

print()
print("=" * 90)
print("ILLUSTRATIVE UNPAID DEVELOPMENT BY LINE OF BUSINESS")
print("=" * 90)

for line_of_business in sorted(lob_totals):

    print(
        f"{line_of_business:<25}"
        f"${lob_totals[line_of_business]:>18,.2f}"
    )

print("-" * 45)

print(
    f"{'TOTAL':<25}"
    f"${sum(lob_totals.values()):>18,.2f}"
)


# --------------------------------------------------
# 12. Validation checks
# --------------------------------------------------

print()
print("=" * 90)
print("VALIDATION")
print("=" * 90)

if len(results) != 18:
    raise ValueError(
        f"Expected 18 target cohort records, found {len(results)}"
    )

if len(age_to_age_factors) != 6:
    raise ValueError("Expected six training age-to-age factors.")

if len(remaining_factors) != 7:
    raise ValueError("Expected seven remaining development factors.")

for row in results:

    if row["total_claims"] <= 0:
        raise ValueError("Invalid target cohort claim count.")

    if row["remaining_development_factor"] < 1.0:
        raise ValueError(
            "Unexpected remaining development factor below 1.0."
        )

    if row["illustrative_unpaid_development"] < -0.01:
        raise ValueError(
            "Unexpected negative illustrative unpaid development."
        )

print(f"Training cohorts: {len(training_cohorts)}")
print(f"Target cohort records: {len(results)}")
print(f"Age-to-age factors: {len(age_to_age_factors)}")
print(f"Remaining development factors: {len(remaining_factors)}")
print("All validation checks passed.")
print(f"Output saved to: {OUTPUT_FILE}")

print()
print("VALIDATION PASSED")
