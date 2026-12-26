
# Project: Healthcare Claims Analytics
# File: 07_paid_claims_development.py
# Purpose: Analyze monthly paid claims development and cumulative
#          paid percentages by service month and development month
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
        service_date = row["service_date"]

        # Include claims with a recorded paid date.
        if not paid_date:
            continue

        service_datetime = datetime.strptime(
            service_date, "%Y-%m-%d"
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

development_results = []

cumulative_paid_by_service_month = defaultdict(float)

for service_month, development_month in sorted(monthly_paid_data):

    monthly_paid = monthly_paid_data[
        (service_month, development_month)
    ]

    cumulative_paid_by_service_month[service_month] += monthly_paid

    cumulative_paid = cumulative_paid_by_service_month[
        service_month
    ]

    development_results.append({
        "service_month": service_month,
        "development_month": development_month,
        "monthly_paid": monthly_paid,
        "cumulative_paid": cumulative_paid
    })


# --------------------------------------------------
# 4. Calculate cumulative paid percentages
#    by development month
# --------------------------------------------------

total_observed_paid = {}

for row in development_results:
    service_month = row["service_month"]

    total_observed_paid[service_month] = max(
        total_observed_paid.get(service_month, 0),
        row["cumulative_paid"]
    )


cumulative_percentage_results = []

for row in development_results:
    service_month = row["service_month"]
    cumulative_paid = row["cumulative_paid"]

    total_paid = total_observed_paid[service_month]

    if total_paid <= 0:
        raise ValueError(
            f"Invalid observed paid total for {service_month}"
        )

    percentage_of_observed_paid = (
        cumulative_paid / total_paid * 100
    )

    cumulative_percentage_results.append({
        "service_month": service_month,
        "development_month": row["development_month"],
        "cumulative_paid": cumulative_paid,
        "percentage_of_observed_paid":
            percentage_of_observed_paid
    })


# --------------------------------------------------
# 5. Export paid claims development results
# --------------------------------------------------

development_output_file = (
    OUTPUT_DIR / "paid_claims_development.csv"
)

development_fieldnames = [
    "service_month",
    "development_month",
    "monthly_paid",
    "cumulative_paid"
]

with open(
    development_output_file,
    "w",
    newline="",
    encoding="utf-8"
) as file:
    writer = csv.DictWriter(
        file,
        fieldnames=development_fieldnames
    )

    writer.writeheader()

    for row in development_results:
        output_row = row.copy()

        output_row["monthly_paid"] = round(
            output_row["monthly_paid"], 2
        )

        output_row["cumulative_paid"] = round(
            output_row["cumulative_paid"], 2
        )

        writer.writerow(output_row)


# --------------------------------------------------
# 6. Export cumulative paid percentages
# --------------------------------------------------

percentage_output_file = (
    OUTPUT_DIR / "cumulative_paid_percentages.csv"
)

percentage_fieldnames = [
    "service_month",
    "development_month",
    "cumulative_paid",
    "percentage_of_observed_paid"
]

with open(
    percentage_output_file,
    "w",
    newline="",
    encoding="utf-8"
) as file:
    writer = csv.DictWriter(
        file,
        fieldnames=percentage_fieldnames
    )

    writer.writeheader()

    for row in cumulative_percentage_results:
        output_row = row.copy()

        output_row["cumulative_paid"] = round(
            output_row["cumulative_paid"], 2
        )

        output_row["percentage_of_observed_paid"] = round(
            output_row["percentage_of_observed_paid"], 2
        )

        writer.writerow(output_row)


# --------------------------------------------------
# 7. Display results and validation checks
# --------------------------------------------------

print("=" * 70)
print("PAID CLAIMS DEVELOPMENT ANALYSIS")
print("=" * 70)

print(
    f"\nPaid development records: "
    f"{len(development_results)}"
)

print(
    f"Cumulative percentage records: "
    f"{len(cumulative_percentage_results)}"
)

print("\nSAMPLE DEVELOPMENT RESULTS")
print("-" * 70)

for row in development_results[:10]:
    print(
        f"{row['service_month']} | "
        f"Development Month: {row['development_month']} | "
        f"Monthly Paid: ${row['monthly_paid']:,.2f} | "
        f"Cumulative Paid: ${row['cumulative_paid']:,.2f}"
    )

print("\nVALIDATION")
print("-" * 70)

if len(development_results) == 0:
    raise ValueError("No paid development records were generated.")

if len(development_results) != len(cumulative_percentage_results):
    raise ValueError(
        "Development and cumulative percentage record counts differ."
    )

for service_month, total_paid in total_observed_paid.items():
    if total_paid <= 0:
        raise ValueError(
            f"Invalid observed paid total for {service_month}"
        )

    final_percentage = max(
        row["percentage_of_observed_paid"]
        for row in cumulative_percentage_results
        if row["service_month"] == service_month
    )

    if abs(final_percentage - 100.0) > 0.000001:
        raise ValueError(
            f"Cumulative paid percentage does not reach "
            f"100% for {service_month}"
        )

print("Development record-count check passed.")
print("Cumulative percentage record-count check passed.")
print("Final cumulative percentage checks passed.")

print("\nOUTPUT FILES")
print("-" * 70)
print(f"Development results: {development_output_file}")
print(f"Cumulative percentages: {percentage_output_file}")

print("\nAnalysis completed successfully.")
