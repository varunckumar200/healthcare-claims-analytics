
# Project: Healthcare Claims Analytics
# File: 03_claims_analytics.py
# Purpose: Perform healthcare actuarial claims analysis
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
enrollment = read_csv("member_enrollment.csv")
claims = read_csv("claims.csv")


print("=" * 70)
print("HEALTHCARE CLAIMS ANALYTICS")
print("=" * 70)


# --------------------------------------------------
# 5. Create member-to-line-of-business lookup
# --------------------------------------------------

member_lob = {
    record["member_id"]: record["line_of_business"]
    for record in members
}


# --------------------------------------------------
# 6. Calculate member months by line of business
# --------------------------------------------------

member_months = defaultdict(float)

for record in enrollment:
    lob = member_lob[record["member_id"]]
    member_months[lob] += float(record["member_months"])


# --------------------------------------------------
# 7. Aggregate claims by line of business
# --------------------------------------------------

lob_claims = defaultdict(lambda: {
    "claim_count": 0,
    "incurred_amount": 0.0,
    "paid_amount": 0.0,
    "paid_claim_count": 0,
    "pending_claim_count": 0
})

for record in claims:
    lob = member_lob[record["member_id"]]

    incurred = float(record["incurred_amount"])
    paid = float(record["paid_amount"])
    status = record["claim_status"]

    lob_claims[lob]["claim_count"] += 1
    lob_claims[lob]["incurred_amount"] += incurred
    lob_claims[lob]["paid_amount"] += paid

    if status == "Paid":
        lob_claims[lob]["paid_claim_count"] += 1

    elif status == "Pending":
        lob_claims[lob]["pending_claim_count"] += 1


# --------------------------------------------------
# 8. Calculate core actuarial metrics by line of business
# --------------------------------------------------

print("\n1. CLAIMS SUMMARY BY LINE OF BUSINESS")
print("-" * 70)

lob_results = []

for lob in sorted(lob_claims):
    claim_count = lob_claims[lob]["claim_count"]
    incurred = lob_claims[lob]["incurred_amount"]
    exposure = member_months[lob]

    claims_pmpm = incurred / exposure if exposure > 0 else 0

    claims_per_1000 = (
        claim_count / exposure * 1000
        if exposure > 0 else 0
    )

    average_claim_cost = (
        incurred / claim_count
        if claim_count > 0 else 0
    )

    result = {
        "line_of_business": lob,
        "member_months": round(exposure, 2),
        "claim_count": claim_count,
        "incurred_claims": round(incurred, 2),
        "claims_pmpm": round(claims_pmpm, 2),
        "claims_per_1000_member_months": round(claims_per_1000, 2),
        "average_incurred_cost_per_claim": round(average_claim_cost, 2)
    }

    lob_results.append(result)

    print(f"\nLine of Business: {lob}")
    print(f"Member Months: {exposure:,.0f}")
    print(f"Total Claims: {claim_count:,}")
    print(f"Total Incurred: ${incurred:,.2f}")
    print(f"Claims PMPM: ${claims_pmpm:,.2f}")
    print(f"Claims per 1,000 Member Months: {claims_per_1000:,.2f}")
    print(f"Average Incurred Cost per Claim: ${average_claim_cost:,.2f}")


# --------------------------------------------------
# 9. Calculate service category costs by line of business
# --------------------------------------------------

print("\n\n2. SERVICE CATEGORY SUMMARY BY LINE OF BUSINESS")
print("-" * 70)

category_summary = defaultdict(lambda: {
    "claim_count": 0,
    "incurred_amount": 0.0
})

for record in claims:
    lob = member_lob[record["member_id"]]
    category = record["service_category"]
    incurred = float(record["incurred_amount"])

    key = (lob, category)

    category_summary[key]["claim_count"] += 1
    category_summary[key]["incurred_amount"] += incurred


category_output = []

for key in sorted(category_summary):
    lob, category = key

    claim_count = category_summary[key]["claim_count"]
    incurred = category_summary[key]["incurred_amount"]
    total_lob_incurred = lob_claims[lob]["incurred_amount"]

    percentage = (
        incurred / total_lob_incurred * 100
        if total_lob_incurred > 0 else 0
    )

    result = {
        "line_of_business": lob,
        "service_category": category,
        "claim_count": claim_count,
        "incurred_amount": round(incurred, 2),
        "percentage_of_lob_incurred": round(percentage, 2)
    }

    category_output.append(result)

    print(
        f"{lob} | {category} | "
        f"Claims: {claim_count:,} | "
        f"Incurred: ${incurred:,.2f} | "
        f"Share: {percentage:.2f}%"
    )


# --------------------------------------------------
# 9A. Calculate overall service category costs
# --------------------------------------------------

print("\n\n3. OVERALL SERVICE CATEGORY SUMMARY")
print("-" * 70)

overall_category_summary = defaultdict(lambda: {
    "claim_count": 0,
    "incurred_amount": 0.0
})

for record in claims:
    category = record["service_category"]
    incurred = float(record["incurred_amount"])

    overall_category_summary[category]["claim_count"] += 1
    overall_category_summary[category]["incurred_amount"] += incurred


total_incurred_all_categories = sum(
    data["incurred_amount"]
    for data in overall_category_summary.values()
)

average_category_output = []

for category in sorted(overall_category_summary):
    claim_count = overall_category_summary[category]["claim_count"]
    incurred = overall_category_summary[category]["incurred_amount"]

    average_cost = incurred / claim_count if claim_count > 0 else 0

    percentage_of_total = (
        incurred / total_incurred_all_categories * 100
        if total_incurred_all_categories > 0 else 0
    )

    result = {
        "service_category": category,
        "total_claims": claim_count,
        "total_incurred": round(incurred, 2),
        "average_cost_per_claim": round(average_cost, 2),
        "percentage_of_total": round(percentage_of_total, 2)
    }

    average_category_output.append(result)

    print(f"\nService Category: {category}")
    print(f"Total Claims: {claim_count:,}")
    print(f"Total Incurred: ${incurred:,.2f}")
    print(f"Average Cost per Claim: ${average_cost:,.2f}")
    print(f"Share of Total Incurred: {percentage_of_total:.2f}%")


# --------------------------------------------------
# 10. Compare paid and incurred claims
# --------------------------------------------------

print("\n\n4. PAID VERSUS INCURRED CLAIMS")
print("-" * 70)

paid_results = []

for lob in sorted(lob_claims):
    data = lob_claims[lob]

    claim_count = data["claim_count"]
    incurred = data["incurred_amount"]
    paid = data["paid_amount"]

    unpaid_difference = incurred - paid

    paid_percentage = (
        paid / incurred * 100
        if incurred > 0 else 0
    )

    result = {
        "line_of_business": lob,
        "claim_count": claim_count,
        "incurred_claims": round(incurred, 2),
        "paid_claims": round(paid, 2),
        "incurred_minus_paid": round(unpaid_difference, 2),
        "paid_as_percentage_of_incurred": round(paid_percentage, 2),
        "paid_claim_count": data["paid_claim_count"],
        "pending_claim_count": data["pending_claim_count"]
    }

    paid_results.append(result)

    print(f"\nLine of Business: {lob}")
    print(f"Total Claims: {claim_count:,}")
    print(f"Total Incurred: ${incurred:,.2f}")
    print(f"Total Paid: ${paid:,.2f}")
    print(f"Incurred Minus Paid: ${unpaid_difference:,.2f}")
    print(f"Paid as Percentage of Incurred: {paid_percentage:.2f}%")
    print(f"Paid Claim Count: {data['paid_claim_count']:,}")
    print(f"Pending Claim Count: {data['pending_claim_count']:,}")


# --------------------------------------------------
# 11. Export analytical results
# --------------------------------------------------

print("\n\n5. EXPORTING ANALYTICAL RESULTS")
print("-" * 70)

export_csv(
    "claims_summary_by_lob.csv",
    [
        "line_of_business",
        "member_months",
        "claim_count",
        "incurred_claims",
        "claims_pmpm",
        "claims_per_1000_member_months",
        "average_incurred_cost_per_claim"
    ],
    lob_results
)

export_csv(
    "service_category_summary.csv",
    [
        "line_of_business",
        "service_category",
        "claim_count",
        "incurred_amount",
        "percentage_of_lob_incurred"
    ],
    category_output
)

export_csv(
    "paid_vs_incurred_summary.csv",
    [
        "line_of_business",
        "claim_count",
        "incurred_claims",
        "paid_claims",
        "incurred_minus_paid",
        "paid_as_percentage_of_incurred",
        "paid_claim_count",
        "pending_claim_count"
    ],
    paid_results
)

export_csv(
    "average_cost_by_category.csv",
    [
        "service_category",
        "total_claims",
        "total_incurred",
        "average_cost_per_claim",
        "percentage_of_total"
    ],
    average_category_output
)


# --------------------------------------------------
# 12. Final summary
# --------------------------------------------------

print("\n" + "=" * 70)
print("ANALYSIS COMPLETE")
print("=" * 70)

print(f"Members Analyzed: {len(members):,}")
print(f"Enrollment Records: {len(enrollment):,}")
print(f"Claims Analyzed: {len(claims):,}")

print("\nFour analytical CSV files generated successfully.")
print(f"Output Directory: {OUTPUT_DIR}")
