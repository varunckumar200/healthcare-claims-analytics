
# Project: Healthcare Claims Analytics
# File: 08_arithmetic_average_development_factors.py
# Purpose: Calculate arithmetic average paid claims age-to-age
#          development factors by development month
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

OUTPUT_DIR.mkdir(exist_ok=True)

CLAIMS_FILE = DATA_DIR / "claims.csv"


# --------------------------------------------------
# 2. Aggregate paid claims by service month
#    and development month
# --------------------------------------------------

monthly_paid_data = defaultdict(float)

with open(CLAIMS_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        paid_date = row["paid_date"]

        if not paid_date:
            continue

        service_datetime = datetime.strptime(
            row["service_date"], "%Y-%m-%d"
        )

        paid_datetime = datetime.strptime(
            paid_date, "%Y-%m-%d"
        )

        service_month = service_datetime.strftime("%Y-%m")

        development_month = (
            (paid_datetime.year - service_datetime.year) * 12
            + paid_datetime.month
            - service_datetime.month
        )

        if development_month < 0:
            raise ValueError(
                f"Paid date precedes service month for "
                f"claim {row['claim_id']}"
            )

        paid_amount = float(row["paid_amount"])

        monthly_paid_data[
            (service_month, development_month)
        ] += paid_amount


# --------------------------------------------------
# 3. Calculate cumulative paid claims
#    by service month and development month
# --------------------------------------------------

cumulative_paid_data = defaultdict(dict)

cumulative_paid_by_service_month = defaultdict(float)

for service_month, development_month in sorted(monthly_paid_data):

    monthly_paid = monthly_paid_data[
        (service_month, development_month)
    ]

    cumulative_paid_by_service_month[service_month] += monthly_paid

    cumulative_paid_data[service_month][development_month] = (
        cumulative_paid_by_service_month[service_month]
    )


# --------------------------------------------------
# 4. Calculate age-to-age development factors
# --------------------------------------------------

development_factors = defaultdict(list)

for service_month, development_data in cumulative_paid_data.items():

    sorted_development_months = sorted(development_data)

    prior_cumulative_paid = None

    for development_month in sorted_development_months:

        cumulative_paid = development_data[development_month]

        if prior_cumulative_paid is not None:

            if prior_cumulative_paid <= 0:
                raise ValueError(
                    f"Invalid prior cumulative paid amount for "
                    f"{service_month}, development month "
                    f"{development_month}"
                )

            development_factor = (
                cumulative_paid / prior_cumulative_paid
            )

            development_factors[development_month].append(
                development_factor
            )

        prior_cumulative_paid = cumulative_paid


# --------------------------------------------------
# 5. Calculate arithmetic average development factors
# --------------------------------------------------

average_development_results = []

for development_month in sorted(development_factors):

    factors = development_factors[development_month]

    if not factors:
        raise ValueError(
            f"No development factors available for "
            f"development month {development_month}"
        )

    average_factor = sum(factors) / len(factors)

    average_development_results.append({
        "development_month": development_month,
        "average_development_factor": average_factor,
        "observation_count": len(factors)
    })


# --------------------------------------------------
# 6. Export arithmetic average development factors
# --------------------------------------------------

output_file = (
    OUTPUT_DIR / "arithmetic_average_development_factors.csv"
)

fieldnames = [
    "development_month",
    "average_development_factor",
    "observation_count"
]

with open(
    output_file,
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )

    writer.writeheader()

    for row in average_development_results:

        output_row = row.copy()

        output_row["average_development_factor"] = round(
            output_row["average_development_factor"], 4
        )

        writer.writerow(output_row)


# --------------------------------------------------
# 7. Display results and validation checks
# --------------------------------------------------

print("=" * 70)
print("ARITHMETIC AVERAGE DEVELOPMENT FACTORS")
print("=" * 70)

print(
    f"\nDevelopment factor records: "
    f"{len(average_development_results)}"
)

print("\nAVERAGE DEVELOPMENT FACTORS")
print("-" * 70)

for row in average_development_results:
    print(
        f"Development Month: {row['development_month']} | "
        f"Average Factor: "
        f"{row['average_development_factor']:.4f} | "
        f"Observations: {row['observation_count']}"
    )


print("\nVALIDATION")
print("-" * 70)

if len(average_development_results) == 0:
    raise ValueError("No average development factors were generated.")

if any(
    row["average_development_factor"] <= 0
    for row in average_development_results
):
    raise ValueError("A development factor is zero or negative.")

if any(
    row["observation_count"] == 0
    for row in average_development_results
):
    raise ValueError("A development factor has no observations.")

print("Development factor record-count check passed.")
print("Positive development factor checks passed.")
print("Observation count checks passed.")

print("\nOUTPUT FILE")
print("-" * 70)
print(f"Development factors: {output_file}")

print("\nAnalysis completed successfully.")
