
# Project: Healthcare Claims Analytics
# File: 09_volume_weighted_development_factors.py
# Purpose: Calculate volume-weighted paid claims age-to-age
#          development factors.
# Author: Varun Kumar

import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path


# --------------------------------------------------
# 1. Define project directories
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "outputs"

CLAIMS_FILE = DATA_DIR / "claims.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "volume_weighted_development_factors.csv"


# --------------------------------------------------
# 2. Aggregate paid claims by service month
#    and development month
# --------------------------------------------------

monthly_paid = defaultdict(float)

with open(CLAIMS_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        paid_date = row["paid_date"].strip()

        if not paid_date:
            continue

        service_date = datetime.strptime(
            row["service_date"], "%Y-%m-%d"
        )

        payment_date = datetime.strptime(
            paid_date, "%Y-%m-%d"
        )

        service_month = service_date.strftime("%Y-%m")

        development_month = (
            (payment_date.year - service_date.year) * 12
            + payment_date.month - service_date.month
        )

        if development_month < 0:
            raise ValueError(
                f"Invalid development month for claim "
                f"{row['claim_id']}"
            )

        paid_amount = float(row["paid_amount"])

        monthly_paid[
            (service_month, development_month)
        ] += paid_amount


# --------------------------------------------------
# 3. Calculate cumulative paid claims by service month
# --------------------------------------------------

service_months = sorted(
    {key[0] for key in monthly_paid}
)

cumulative_paid = {}

for service_month in service_months:

    development_months = sorted(
        development_month
        for month, development_month in monthly_paid
        if month == service_month
    )

    running_total = 0.0

    for development_month in development_months:

        running_total += monthly_paid[
            (service_month, development_month)
        ]

        cumulative_paid[
            (service_month, development_month)
        ] = running_total


# --------------------------------------------------
# 4. Calculate volume-weighted development factors
# --------------------------------------------------

total_cumulative_paid = defaultdict(float)
total_prior_cumulative_paid = defaultdict(float)
observation_count = defaultdict(int)

for service_month in service_months:

    development_months = sorted(
        development_month
        for month, development_month in cumulative_paid
        if month == service_month
    )

    previous_cumulative_paid = None

    for development_month in development_months:

        current_cumulative_paid = cumulative_paid[
            (service_month, development_month)
        ]

        if previous_cumulative_paid is not None:

            total_cumulative_paid[
                development_month
            ] += current_cumulative_paid

            total_prior_cumulative_paid[
                development_month
            ] += previous_cumulative_paid

            observation_count[development_month] += 1

        previous_cumulative_paid = current_cumulative_paid


development_factors = {}

for development_month in sorted(total_cumulative_paid):

    numerator = total_cumulative_paid[development_month]
    denominator = total_prior_cumulative_paid[development_month]

    if denominator <= 0:
        raise ValueError(
            f"Invalid prior cumulative paid amount "
            f"for development month {development_month}"
        )

    factor = numerator / denominator

    development_factors[development_month] = factor


# --------------------------------------------------
# 5. Export volume-weighted development factors
# --------------------------------------------------

with open(
    OUTPUT_FILE, "w", newline="", encoding="utf-8"
) as file:

    fieldnames = [
        "development_month",
        "total_cumulative_paid",
        "total_prior_cumulative_paid",
        "volume_weighted_development_factor",
        "observation_count"
    ]

    writer = csv.DictWriter(
        file, fieldnames=fieldnames
    )

    writer.writeheader()

    for development_month in sorted(development_factors):

        writer.writerow({
            "development_month": development_month,
            "total_cumulative_paid": round(
                total_cumulative_paid[development_month], 2
            ),
            "total_prior_cumulative_paid": round(
                total_prior_cumulative_paid[development_month], 2
            ),
            "volume_weighted_development_factor": round(
                development_factors[development_month], 4
            ),
            "observation_count": observation_count[development_month]
        })


# --------------------------------------------------
# 6. Display results
# --------------------------------------------------

print("=" * 70)
print("VOLUME-WEIGHTED PAID CLAIMS DEVELOPMENT FACTORS")
print("=" * 70)

print()

print(f"{'Development Month':<22}"
      f"{'Weighted Factor':<22}"
      f"{'Observations':<15}")

print("-" * 60)

for development_month in sorted(development_factors):

    print(
        f"{development_month:<22}"
        f"{development_factors[development_month]:<22.4f}"
        f"{observation_count[development_month]:<15}"
    )


# --------------------------------------------------
# 7. Validation checks
# --------------------------------------------------

print()
print("=" * 70)
print("VALIDATION")
print("=" * 70)

if not development_factors:
    raise ValueError("No development factors were calculated.")

for development_month, factor in development_factors.items():

    if factor <= 0:
        raise ValueError(
            f"Non-positive development factor "
            f"for month {development_month}"
        )

    if observation_count[development_month] == 0:
        raise ValueError(
            f"No observations for development month "
            f"{development_month}"
        )

print(f"Development factor records: {len(development_factors)}")
print("All development factors are positive.")
print("All development months have observations.")
print(f"Output saved to: {OUTPUT_FILE}")

print()
print("VALIDATION PASSED")
