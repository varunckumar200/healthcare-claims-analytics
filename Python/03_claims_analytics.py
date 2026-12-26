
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
# 2. Define a function to read CSV files
# --------------------------------------------------

def read_csv(filename):

    file_path = DATA_DIR / filename

    with open(file_path, mode="r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


# --------------------------------------------------
# 3. Define a function to export CSV results
# --------------------------------------------------

def export_csv(filename, fieldnames, records):

    file_path = OUTPUT_DIR / filename

    with open(file_path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(f"Exported: {file_path}")


# --------------------------------------------------
# 4. Load the datasets
# --------------------------------------------------

members = read_csv("members.csv")
enrollment = read_csv("member_enrollment.csv")
claims = read_csv("claims.csv")

print("=" * 70)
print("HEALTHCARE CLAIMS ANALYTICS")
print("=" * 70)


# --------------------------------------------------
# 5. Create member-to-LOB lookup
# --------------------------------------------------

member_lob = {
    record["member_id"]: record["line_of_business"]
    for record in members
}


# --------------------------------------------------
# 6. Calculate member months by LOB
# --------------------------------------------------

member_months = defaultdict(float)

for record in enrollment:

    lob = member_lob[record["member_id"]]
    member_months[lob] += float(record["member_months"])


# --------------------------------------------------
# 7. Aggregate claims by LOB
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
# 8. Calculate core actuarial metrics by LOB
# --------------------------------------------------

print("\n1. CLAIMS AND EXPOSURE ANALYSIS")

lob_results = []

for lob in sorted(lob_claims):

    exposure = member_months[lob]
    data = lob_claims[lob]

    claim_count = data["claim_count"]
    incurred = data["incurred_amount"]
    paid = data["paid_amount"]

    pmpm = incurred / exposure if exposure > 0 else 0

    utilization = (
        claim_count / exposure * 1000
        if exposure > 0 else 0
    )

    average_claim_cost = (
        incurred / claim_count
        if claim_count > 0 else 0
    )

    lob_results.append({
        "line_of_business": lob,
        "member_months": round(exposure, 2),
        "claim_count": claim_count,
        "incurred_claims": round(incurred, 2),
        "claims_pmpm": round(pmpm, 2),
        "claims_per_1000_member_months": round(utilization, 2),
        "average_incurred_cost_per_claim": round(average_claim_cost, 2)
    })

    print(f"\nLine of Business: {lob}")
    print(f"Member Months: {exposure:,.2f}")
    print(f"Claim Count: {claim_count:,}")
    print(f"Incurred Claims: ${incurred:,.2f}")
    print(f"Claims PMPM: ${pmpm:,.2f}")
    print(f"Claims per 1,000 Member Months: {utilization:,.2f}")
    print(f"Average Incurred Cost per Claim: ${average_claim_cost:,.2f}")


# --------------------------------------------------
# 9. Analyze service category costs by LOB
# --------------------------------------------------

print("\n" + "=" * 70)
print("2. SERVICE CATEGORY COST ANALYSIS")
print("=" * 70)

category_results = defaultdict(lambda: {
    "claim_count": 0,
    "incurred_amount": 0.0
})

lob_category_totals = defaultdict(float)

for record in claims:

    lob = member_lob[record["member_id"]]
    category = record["service_category"]

    incurred = float(record["incurred_amount"])

    key = (lob, category)

    category_results[key]["claim_count"] += 1
    category_results[key]["incurred_amount"] += incurred

    lob_category_totals[lob] += incurred

category_output = []

for (lob, category), data in sorted(category_results.items()):

    incurred = data["incurred_amount"]
    total_lob_incurred = lob_category_totals[lob]

    cost_share = (
        incurred / total_lob_incurred * 100
        if total_lob_incurred > 0 else 0
    )

    category_output.append({
        "line_of_business": lob,
        "service_category": category,
        "claim_count": data["claim_count"],
        "incurred_amount": round(incurred, 2),
        "percentage_of_lob_incurred": round(cost_share, 2)
    })

    print(
        f"{lob} | {category} | "
        f"Claims: {data['claim_count']:,} | "
        f"Incurred: ${incurred:,.2f} | "
        f"Cost Share: {cost_share:.2f}%"
    )


# --------------------------------------------------
# 9A. Calculate average cost and overall cost share
# by service category across all lines of business
# --------------------------------------------------

print("\nAVERAGE INCURRED COST BY SERVICE CATEGORY")

overall_category_results = defaultdict(lambda: {
    "claim_count": 0,
    "incurred_amount": 0.0
})

for record in claims:

    category = record["service_category"]
    incurred = float(record["incurred_amount"])

    overall_category_results[category]["claim_count"] += 1
    overall_category_results[category]["incurred_amount"] += incurred

total_incurred_all_categories = sum(
    data["incurred_amount"]
    for data in overall_category_results.values()
)

average_category_output = []

for category, data in sorted(
    overall_category_results.items(),
    key=lambda item: item[1]["incurred_amount"] / item[1]["claim_count"],
    reverse=True
):

    claim_count = data["claim_count"]
    incurred = data["incurred_amount"]

    average_cost = incurred / claim_count

    percentage_of_total = (
        incurred / total_incurred_all_categories * 100
        if total_incurred_all_categories > 0 else 0
    )

    average_category_output.append({
        "service_category": category,
        "total_claims": claim_count,
        "total_incurred": round(incurred, 2),
        "average_cost_per_claim": round(average_cost, 2),
        "percentage_of_total": round(percentage_of_total, 2)
    })

    print(
        f"{category} | "
        f"Claims: {claim_count:,} | "
        f"Total Incurred: ${incurred:,.2f} | "
        f"Average Cost per Claim: ${average_cost:,.2f} | "
        f"Percentage of Total: {percentage_of_total:.2f}%"
    )


# --------------------------------------------------
# 10. Analyze paid versus incurred claims
# --------------------------------------------------

print("\n" + "=" * 70)
print("3. PAID VERSUS INCURRED ANALYSIS")
print("=" * 70)

paid_results = []

for lob in sorted(lob_claims):

    data = lob_claims[lob]

    incurred = data["incurred_amount"]
    paid = data["paid_amount"]

    unpaid_difference = incurred - paid

    paid_percentage = (
        paid / incurred * 100
        if incurred > 0 else 0
    )

    result = {
        "line_of_business": lob,
        "incurred_claims": round(incurred, 2),
        "paid_claims": round(paid, 2),
        "incurred_minus_paid": round(unpaid_difference, 2),
        "paid_as_percentage_of_incurred": round(paid_percentage, 2),
        "paid_claim_count": data["paid_claim_count"],
        "pending_claim_count": data["pending_claim_count"]
    }

    paid_results.append(result)

    print(f"\nLine of Business: {lob}")
    print(f"Incurred Claims: ${incurred:,.2f}")
    print(f"Paid Claims: ${paid:,.2f}")
    print(f"Incurred Minus Paid: ${unpaid_difference:,.2f}")
    print(f"Paid as % of Incurred: {paid_percentage:.2f}%")
    print(f"Paid Claim Count: {data['paid_claim_count']:,}")
    print(f"Pending Claim Count: {data['pending_claim_count']:,}")


# --------------------------------------------------
# 11. Export analytical results
# --------------------------------------------------

print("\n" + "=" * 70)
print("4. EXPORTING ANALYTICAL RESULTS")
print("=" * 70)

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

print(f"Lines of business analyzed: {len(lob_results)}")
print(f"Claims analyzed: {len(claims):,}")
print(f"Total member months: {sum(member_months.values()):,.2f}")

print("\nFour analytical CSV files were generated.")
print(f"Output directory: {OUTPUT_DIR}")
