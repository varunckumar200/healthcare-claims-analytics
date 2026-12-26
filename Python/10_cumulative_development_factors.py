
# Project: Healthcare Claims Analytics
# File: 10_cumulative_development_factors.py
# Purpose: Calculate cumulative development factors using
#          volume-weighted age-to-age development factors.
# Author: Varun Kumar

import csv
from pathlib import Path


# --------------------------------------------------
# 1. Define project directories
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "cumulative_development_factors.csv"


# --------------------------------------------------
# 2. Define volume-weighted age-to-age factors
# --------------------------------------------------

# These factors match SQL Script 13, rounded to four decimals.
# If the factors in SQL Script 13 change, update these values.

age_to_age_factors = {
    0: 7.4004,
    1: 1.9413,
    2: 1.4927,
    3: 1.3366,
    4: 1.2518,
    5: 1.0869
}


# --------------------------------------------------
# 3. Calculate cumulative development factors
# --------------------------------------------------

cumulative_factors = {}

for development_month in range(6):

    cumulative_factor = 1.0

    for month in range(development_month, 6):
        cumulative_factor *= age_to_age_factors[month]

    cumulative_factors[development_month] = cumulative_factor


# Development month 6 is the end of the selected horizon.
cumulative_factors[6] = 1.0000


# --------------------------------------------------
# 4. Export cumulative development factors
# --------------------------------------------------

with open(
    OUTPUT_FILE, "w", newline="", encoding="utf-8"
) as file:

    fieldnames = [
        "development_month",
        "age_to_age_factor",
        "cumulative_development_factor"
    ]

    writer = csv.DictWriter(
        file, fieldnames=fieldnames
    )

    writer.writeheader()

    for development_month in range(7):

        age_to_age_factor = age_to_age_factors.get(
            development_month
        )

        writer.writerow({
            "development_month": development_month,
            "age_to_age_factor": (
                round(age_to_age_factor, 4)
                if age_to_age_factor is not None
                else ""
            ),
            "cumulative_development_factor": round(
                cumulative_factors[development_month], 4
            )
        })


# --------------------------------------------------
# 5. Display results
# --------------------------------------------------

print("=" * 75)
print("CUMULATIVE PAID CLAIMS DEVELOPMENT FACTORS")
print("=" * 75)

print()

print(
    f"{'Development Month':<22}"
    f"{'Age-to-Age Factor':<22}"
    f"{'Cumulative Factor':<22}"
)

print("-" * 66)

for development_month in range(7):

    age_to_age_factor = age_to_age_factors.get(
        development_month
    )

    age_to_age_display = (
        f"{age_to_age_factor:.4f}"
        if age_to_age_factor is not None
        else "N/A"
    )

    print(
        f"{development_month:<22}"
        f"{age_to_age_display:<22}"
        f"{cumulative_factors[development_month]:<22.4f}"
    )


# --------------------------------------------------
# 6. Validation checks
# --------------------------------------------------

print()
print("=" * 75)
print("VALIDATION")
print("=" * 75)

if len(cumulative_factors) != 7:
    raise ValueError("Expected seven cumulative development factors.")

for development_month, factor in cumulative_factors.items():

    if factor <= 0:
        raise ValueError(
            f"Invalid cumulative development factor "
            f"for development month {development_month}"
        )

if cumulative_factors[6] != 1.0000:
    raise ValueError(
        "Development month 6 must have a cumulative factor of 1.0000."
    )

for development_month in range(6):

    if cumulative_factors[development_month] < 1.0:
        raise ValueError(
            f"Unexpected cumulative factor below 1.0 "
            f"for development month {development_month}"
        )

print(f"Cumulative development factor records: {len(cumulative_factors)}")
print("All cumulative development factors are positive.")
print("Development month 6 has a cumulative factor of 1.0000.")
print(f"Output saved to: {OUTPUT_FILE}")

print()
print("VALIDATION PASSED")
