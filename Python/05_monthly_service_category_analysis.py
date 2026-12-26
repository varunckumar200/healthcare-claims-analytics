
# Project: Healthcare Claims Analytics
# File: 05_monthly_service_category_analysis.py
# Purpose: Analyze monthly healthcare claims by service category and line of business
# Author: Varun Kumar

import csv
from collections import defaultdict
from pathlib import Path


# --------------------------------------------------
# 1. Define project directories
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. Define function to read CSV files
# --------------------------------------------------

def read_csv(filename):
    file_path = DATA_DIR / filename

    with open(file_path, mode="r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


# --------------------------------------------------
# 3. Define function to export CSV files
# --------------------------------------------------

def export_csv(filename, fieldnames, records):
    file_path = OUTPUT_DIR / filename

    with open(file_path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(f"Exported: {file_path}")


# --------------------------------------------------
# 4. Load datasets
# --------------------------------------------------

members = read_csv("members.csv")
claims = read_csv("claims.csv")


# --------------------------------------------------
# 5. Create member-to-line-of-business lookup
# --------------------------------------------------

member_lob = {
    record["member_id"]: record["line_of_business"]
    for record in members
}


# --------------------------------------------------
# 6. Aggregate monthly claims by category and LOB
# --------------------------------------------------

monthly_category_data = defaultdict(lambda: {
    "claim_count": 0,
    "incurred_amount": 0.0,
    "paid_amount": 0.0
})

for record in claims:
    lob = member_lob[record["member_id"]]
    month = record["service_date"][:7]
    category = record["service_category"]

    incurred = float(record["incurred_amount"])
    paid = float(record["paid_amount"])

    key = (lob, month, category)

    monthly_category_data[key]["claim_count"] += 1
    monthly_category_data[key]["incurred_amount"] += incurred
    monthly_category_data[key]["paid_amount"] += paid


# --------------------------------------------------
# 7. Calculate monthly category metrics
# --------------------------------------------------

print("=" * 75)
print("MONTHLY CLAIMS ANALYSIS BY SERVICE CATEGORY")
print("=" * 75)

monthly_results = []

for lob, month, category in sorted(monthly_category_data):

    data = monthly_category_data[(lob, month, category)]

    claim_count = data["claim_count"]
    incurred = data["incurred_amount"]
    paid = data["paid_amount"]

    average_incurred_per_claim = (
        incurred / claim_count if claim_count > 0 else 0
    )

    paid_to_incurred_percentage = (
        paid / incurred * 100 if incurred > 0 else 0
    )

    result = {
        "line_of_business": lob,
        "month": month,
        "service_category": category,
        "claim_count": claim_count,
        "incurred_claims": round(incurred, 2),
        "paid_claims": round(paid, 2),
        "average_incurred_per_claim": round(
            average_incurred_per_claim, 2
        ),
        "paid_to_incurred_percentage": round(
            paid_to_incurred_percentage, 2
        )
    }

    monthly_results.append(result)

    print(
        f"{lob} | {month} | {category} | "
        f"Claims: {claim_count:,} | "
        f"Incurred: ${incurred:,.2f} | "
        f"Average per Claim: ${average_incurred_per_claim:,.2f}"
    )


# --------------------------------------------------
# 8. Calculate annual service category summaries
# --------------------------------------------------

print("\n\nANNUAL CLAIMS SUMMARY BY SERVICE CATEGORY")
print("=" * 75)

annual_category_data = defaultdict(lambda: {
    "claim_count": 0,
    "incurred_amount": 0.0,
    "paid_amount": 0.0
})

for result in monthly_results:

    key = (
        result["line_of_business"],
        result["service_category"]
    )

    annual_category_data[key]["claim_count"] += result["claim_count"]
    annual_category_data[key]["incurred_amount"] += (
        result["incurred_claims"]
    )
    annual_category_data[key]["paid_amount"] += (
        result["paid_claims"]
    )


annual_results = []

for lob, category in sorted(annual_category_data):

    data = annual_category_data[(lob, category)]

    claim_count = data["claim_count"]
    incurred = data["incurred_amount"]
    paid = data["paid_amount"]

    average_incurred_per_claim = (
        incurred / claim_count if claim_count > 0 else 0
    )

    result = {
        "line_of_business": lob,
        "service_category": category,
        "claim_count": claim_count,
        "incurred_claims": round(incurred, 2),
        "paid_claims": round(paid, 2),
        "average_incurred_per_claim": round(
            average_incurred_per_claim, 2
        )
    }

    annual_results.append(result)

    print(f"\nLine of Business: {lob}")
    print(f"Service Category: {category}")
    print(f"Claim Count: {claim_count:,}")
    print(f"Incurred Claims: ${incurred:,.2f}")
    print(f"Paid Claims: ${paid:,.2f}")
    print(
        f"Average Incurred per Claim: "
        f"${average_incurred_per_claim:,.2f}"
    )


# --------------------------------------------------
# 9. Calculate service category cost distribution
# --------------------------------------------------

print("\n\nSERVICE CATEGORY SHARE OF ANNUAL INCURRED CLAIMS")
print("=" * 75)

lob_totals = defaultdict(float)

for result in annual_results:
    lob_totals[result["line_of_business"]] += (
        result["incurred_claims"]
    )


for result in annual_results:

    lob = result["line_of_business"]
    incurred = result["incurred_claims"]

    share = (
        incurred / lob_totals[lob] * 100
        if lob_totals[lob] > 0 else 0
    )

    result["share_of_lob_incurred_percentage"] = round(share, 2)

    print(
        f"{lob} | {result['service_category']} | "
        f"Incurred: ${incurred:,.2f} | "
        f"Share: {share:.2f}%"
    )


# --------------------------------------------------
# 10. Export analytical results
# --------------------------------------------------

print("\n\nEXPORTING SERVICE CATEGORY ANALYSIS")
print("=" * 75)

export_csv(
    "monthly_service_category_analysis.csv",
    [
        "line_of_business",
        "month",
        "service_category",
        "claim_count",
        "incurred_claims",
        "paid_claims",
        "average_incurred_per_claim",
        "paid_to_incurred_percentage"
    ],
    monthly_results
)

export_csv(
    "annual_service_category_summary.csv",
    [
        "line_of_business",
        "service_category",
        "claim_count",
        "incurred_claims",
        "paid_claims",
        "average_incurred_per_claim",
        "share_of_lob_incurred_percentage"
    ],
    annual_results
)


# --------------------------------------------------
# 11. Final summary
# --------------------------------------------------

print("\n" + "=" * 75)
print("SERVICE CATEGORY ANALYSIS COMPLETE")
print("=" * 75)

print(f"Monthly Records Analyzed: {len(monthly_results):,}")
print(f"Annual LOB and Category Summaries: {len(annual_results):,}")
print("\nTwo analytical CSV files generated successfully.")
print(f"Output Directory: {OUTPUT_DIR}")
