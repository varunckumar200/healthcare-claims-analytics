
# Project: Healthcare Claims Analytics
# File: 06_service_category_pmpm.py
# Purpose: Analyze monthly and annual service-category PMPM,
#          utilization, average claim costs, and cost distribution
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

OUTPUT_DIR.mkdir(exist_ok=True)

MEMBERS_FILE = DATA_DIR / "members.csv"
ENROLLMENT_FILE = DATA_DIR / "member_enrollment.csv"
CLAIMS_FILE = DATA_DIR / "claims.csv"


# --------------------------------------------------
# 2. Load member information
# --------------------------------------------------

member_lob = {}

with open(MEMBERS_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        member_lob[row["member_id"]] = row["line_of_business"]


# --------------------------------------------------
# 3. Aggregate monthly member months by LOB
# --------------------------------------------------

monthly_member_months = defaultdict(float)

with open(ENROLLMENT_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        lob = member_lob[row["member_id"]]
        month = row["enrollment_month"]
        member_months = float(row["member_months"])

        monthly_member_months[(lob, month)] += member_months


# --------------------------------------------------
# 4. Aggregate claims by LOB, month, and category
# --------------------------------------------------

monthly_category_data = defaultdict(
    lambda: {
        "claim_count": 0,
        "incurred_amount": 0.0,
        "paid_amount": 0.0
    }
)

with open(CLAIMS_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        lob = member_lob[row["member_id"]]
        month = row["service_date"][:7]
        category = row["service_category"]

        incurred = float(row["incurred_amount"])
        paid = float(row["paid_amount"])

        key = (lob, month, category)

        monthly_category_data[key]["claim_count"] += 1
        monthly_category_data[key]["incurred_amount"] += incurred
        monthly_category_data[key]["paid_amount"] += paid


# --------------------------------------------------
# 5. Calculate total monthly incurred claims by LOB
# --------------------------------------------------

monthly_lob_incurred = defaultdict(float)

for (lob, month, category), values in monthly_category_data.items():
    monthly_lob_incurred[(lob, month)] += values["incurred_amount"]


# --------------------------------------------------
# 6. Calculate monthly service-category metrics
# --------------------------------------------------

monthly_results = []

for key in sorted(monthly_category_data):
    lob, month, category = key

    values = monthly_category_data[key]

    member_months = monthly_member_months[(lob, month)]

    claim_count = values["claim_count"]
    incurred = values["incurred_amount"]
    paid = values["paid_amount"]

    monthly_total_incurred = monthly_lob_incurred[(lob, month)]

    if member_months <= 0:
        raise ValueError(
            f"Invalid member months for {lob}, {month}"
        )

    if monthly_total_incurred <= 0:
        raise ValueError(
            f"Invalid monthly incurred total for {lob}, {month}"
        )

    incurred_pmpm = incurred / member_months

    claims_per_1000_member_months = (
        claim_count / member_months
    ) * 1000

    average_incurred_per_claim = (
        incurred / claim_count if claim_count > 0 else 0
    )

    paid_to_incurred_percentage = (
        paid / incurred * 100 if incurred > 0 else 0
    )

    share_of_monthly_lob_incurred_percentage = (
        incurred / monthly_total_incurred * 100
    )

    monthly_results.append({
        "line_of_business": lob,
        "service_month": month,
        "service_category": category,
        "member_months": member_months,
        "claim_count": claim_count,
        "incurred_amount": incurred,
        "paid_amount": paid,
        "incurred_pmpm": incurred_pmpm,
        "claims_per_1000_member_months": claims_per_1000_member_months,
        "average_incurred_per_claim": average_incurred_per_claim,
        "paid_to_incurred_percentage": paid_to_incurred_percentage,
        "share_of_monthly_lob_incurred_percentage":
            share_of_monthly_lob_incurred_percentage
    })


# --------------------------------------------------
# 7. Calculate annual service-category metrics
#    directly from unrounded source data
# --------------------------------------------------

annual_category_data = defaultdict(
    lambda: {
        "claim_count": 0,
        "incurred_amount": 0.0,
        "paid_amount": 0.0
    }
)

annual_lob_incurred = defaultdict(float)
annual_member_months = defaultdict(float)

# Aggregate annual claims by LOB and category.
for (lob, month, category), values in monthly_category_data.items():
    annual_key = (lob, category)

    annual_category_data[annual_key]["claim_count"] += (
        values["claim_count"]
    )

    annual_category_data[annual_key]["incurred_amount"] += (
        values["incurred_amount"]
    )

    annual_category_data[annual_key]["paid_amount"] += (
        values["paid_amount"]
    )

    annual_lob_incurred[lob] += values["incurred_amount"]


# Aggregate annual member months once per LOB and month.
for (lob, month), member_months in monthly_member_months.items():
    annual_member_months[lob] += member_months


# Calculate annual metrics.
annual_results = []

for key in sorted(annual_category_data):
    lob, category = key

    values = annual_category_data[key]

    member_months = annual_member_months[lob]

    claim_count = values["claim_count"]
    incurred = values["incurred_amount"]
    paid = values["paid_amount"]

    total_lob_incurred = annual_lob_incurred[lob]

    if member_months <= 0:
        raise ValueError(
            f"Invalid annual member months for {lob}"
        )

    if total_lob_incurred <= 0:
        raise ValueError(
            f"Invalid annual incurred total for {lob}"
        )

    incurred_pmpm = incurred / member_months

    claims_per_1000_member_months = (
        claim_count / member_months
    ) * 1000

    average_incurred_per_claim = (
        incurred / claim_count if claim_count > 0 else 0
    )

    paid_to_incurred_percentage = (
        paid / incurred * 100 if incurred > 0 else 0
    )

    share_of_annual_lob_incurred_percentage = (
        incurred / total_lob_incurred * 100
    )

    annual_results.append({
        "line_of_business": lob,
        "service_category": category,
        "member_months": member_months,
        "claim_count": claim_count,
        "incurred_amount": incurred,
        "paid_amount": paid,
        "incurred_pmpm": incurred_pmpm,
        "claims_per_1000_member_months": claims_per_1000_member_months,
        "average_incurred_per_claim": average_incurred_per_claim,
        "paid_to_incurred_percentage": paid_to_incurred_percentage,
        "share_of_annual_lob_incurred_percentage":
            share_of_annual_lob_incurred_percentage
    })


# --------------------------------------------------
# 8. Export monthly results
# --------------------------------------------------

monthly_output_file = OUTPUT_DIR / "monthly_service_category_pmpm.csv"

monthly_fieldnames = [
    "line_of_business",
    "service_month",
    "service_category",
    "member_months",
    "claim_count",
    "incurred_amount",
    "paid_amount",
    "incurred_pmpm",
    "claims_per_1000_member_months",
    "average_incurred_per_claim",
    "paid_to_incurred_percentage",
    "share_of_monthly_lob_incurred_percentage"
]

with open(
    monthly_output_file,
    "w",
    newline="",
    encoding="utf-8"
) as file:
    writer = csv.DictWriter(file, fieldnames=monthly_fieldnames)
    writer.writeheader()

    for row in monthly_results:
        output_row = row.copy()

        for field in [
            "member_months",
            "incurred_amount",
            "paid_amount",
            "incurred_pmpm",
            "average_incurred_per_claim"
        ]:
            output_row[field] = round(output_row[field], 2)

        for field in [
            "claims_per_1000_member_months",
            "paid_to_incurred_percentage",
            "share_of_monthly_lob_incurred_percentage"
        ]:
            output_row[field] = round(output_row[field], 2)

        writer.writerow(output_row)


# --------------------------------------------------
# 9. Export annual results
# --------------------------------------------------

annual_output_file = OUTPUT_DIR / "annual_service_category_pmpm_summary.csv"

annual_fieldnames = [
    "line_of_business",
    "service_category",
    "member_months",
    "claim_count",
    "incurred_amount",
    "paid_amount",
    "incurred_pmpm",
    "claims_per_1000_member_months",
    "average_incurred_per_claim",
    "paid_to_incurred_percentage",
    "share_of_annual_lob_incurred_percentage"
]

with open(
    annual_output_file,
    "w",
    newline="",
    encoding="utf-8"
) as file:
    writer = csv.DictWriter(file, fieldnames=annual_fieldnames)
    writer.writeheader()

    for row in annual_results:
        output_row = row.copy()

        for field in [
            "member_months",
            "incurred_amount",
            "paid_amount",
            "incurred_pmpm",
            "average_incurred_per_claim"
        ]:
            output_row[field] = round(output_row[field], 2)

        for field in [
            "claims_per_1000_member_months",
            "paid_to_incurred_percentage",
            "share_of_annual_lob_incurred_percentage"
        ]:
            output_row[field] = round(output_row[field], 2)

        writer.writerow(output_row)


# --------------------------------------------------
# 10. Display results and validation checks
# --------------------------------------------------

print("=" * 70)
print("SERVICE CATEGORY PMPM AND UTILIZATION ANALYSIS")
print("=" * 70)

print("\nMONTHLY ANALYSIS")
print("-" * 70)
print(f"Monthly service-category records: {len(monthly_results)}")

print("\nANNUAL SERVICE-CATEGORY SUMMARY")
print("-" * 70)

for row in annual_results:
    print(
        f"{row['line_of_business']} | "
        f"{row['service_category']} | "
        f"Member Months: {row['member_months']:,.0f} | "
        f"Claims: {row['claim_count']:,} | "
        f"Incurred: ${row['incurred_amount']:,.2f} | "
        f"Paid: ${row['paid_amount']:,.2f} | "
        f"PMPM: ${row['incurred_pmpm']:,.2f} | "
        f"Claims/1,000 MM: "
        f"{row['claims_per_1000_member_months']:,.2f} | "
        f"Average Cost/Claim: "
        f"${row['average_incurred_per_claim']:,.2f} | "
        f"Annual Cost Share: "
        f"{row['share_of_annual_lob_incurred_percentage']:.2f}%"
    )

print("\nVALIDATION")
print("-" * 70)

print(f"Expected monthly records: 144")
print(f"Actual monthly records:   {len(monthly_results)}")

print(f"Expected annual records: 12")
print(f"Actual annual records:   {len(annual_results)}")

if len(monthly_results) != 144:
    raise ValueError("Monthly record count does not equal 144.")

if len(annual_results) != 12:
    raise ValueError("Annual record count does not equal 12.")

print("\nAll record-count checks passed.")

print("\nOUTPUT FILES")
print("-" * 70)
print(f"Monthly results: {monthly_output_file}")
print(f"Annual results:  {annual_output_file}")

print("\nAnalysis completed successfully.")
