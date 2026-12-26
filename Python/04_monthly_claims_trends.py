
# Project: Healthcare Claims Analytics
# File: 04_monthly_claims_trends.py
# Purpose: Analyze monthly healthcare claims trends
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
print("MONTHLY HEALTHCARE CLAIMS TREND ANALYSIS")
print("=" * 70)


# --------------------------------------------------
# 5. Create member-to-line-of-business lookup
# --------------------------------------------------

member_lob = {
    record["member_id"]: record["line_of_business"]
    for record in members
}


# --------------------------------------------------
# 6. Aggregate monthly member months
# --------------------------------------------------

monthly_member_months = defaultdict(float)

for record in enrollment:
    lob = member_lob[record["member_id"]]
    month = record["enrollment_month"]

    monthly_member_months[(lob, month)] += float(
        record["member_months"]
    )


# --------------------------------------------------
# 7. Aggregate monthly claims
# --------------------------------------------------

monthly_claims = defaultdict(lambda: {
    "claim_count": 0,
    "incurred_amount": 0.0,
    "paid_amount": 0.0
})

for record in claims:
    lob = member_lob[record["member_id"]]
    month = record["service_date"][:7]

    incurred = float(record["incurred_amount"])
    paid = float(record["paid_amount"])

    key = (lob, month)

    monthly_claims[key]["claim_count"] += 1
    monthly_claims[key]["incurred_amount"] += incurred
    monthly_claims[key]["paid_amount"] += paid


# --------------------------------------------------
# 8. Calculate monthly claims metrics
# --------------------------------------------------

print("\n1. MONTHLY CLAIMS TRENDS BY LINE OF BUSINESS")
print("-" * 70)

monthly_results = []

for lob in sorted(member_lob.values()):
    # Each LOB is processed once below using the unique set.
    pass

previous_month_metrics = {}

for lob in sorted(set(member_lob.values())):
    for month in sorted(
        month for line, month in monthly_member_months
        if line == lob
    ):

        exposure = monthly_member_months[(lob, month)]

        claim_data = monthly_claims[(lob, month)]

        claim_count = claim_data["claim_count"]
        incurred = claim_data["incurred_amount"]
        paid = claim_data["paid_amount"]

        claims_pmpm = incurred / exposure if exposure > 0 else 0

        previous = previous_month_metrics.get(lob)

        if previous is None:
            incurred_change = 0
            incurred_change_percentage = 0
            pmpm_change = 0
            pmpm_change_percentage = 0

        else:
            incurred_change = incurred - previous["incurred"]

            incurred_change_percentage = (
                incurred_change / previous["incurred"] * 100
                if previous["incurred"] != 0 else 0
            )

            pmpm_change = claims_pmpm - previous["pmpm"]

            pmpm_change_percentage = (
                pmpm_change / previous["pmpm"] * 100
                if previous["pmpm"] != 0 else 0
            )

        result = {
            "line_of_business": lob,
            "month": month,
            "member_months": round(exposure, 2),
            "claim_count": claim_count,
            "incurred_claims": round(incurred, 2),
            "paid_claims": round(paid, 2),
            "claims_pmpm": round(claims_pmpm, 2),
            "incurred_change_from_prior_month": round(incurred_change, 2),
            "incurred_change_percentage": round(
                incurred_change_percentage, 2
            ),
            "pmpm_change_from_prior_month": round(pmpm_change, 2),
            "pmpm_change_percentage": round(
                pmpm_change_percentage, 2
            )
        }

        monthly_results.append(result)

        print(
            f"{lob} | {month} | "
            f"Claims: {claim_count:,} | "
            f"Incurred: ${incurred:,.2f} | "
            f"Member Months: {exposure:,.0f} | "
            f"PMPM: ${claims_pmpm:,.2f}"
        )

        previous_month_metrics[lob] = {
            "incurred": incurred,
            "pmpm": claims_pmpm
        }


# --------------------------------------------------
# 9. Calculate annual summary by line of business
# --------------------------------------------------

print("\n\n2. ANNUAL CLAIMS SUMMARY BY LINE OF BUSINESS")
print("-" * 70)

annual_summary = []

for lob in sorted(set(member_lob.values())):

    lob_months = [
        result for result in monthly_results
        if result["line_of_business"] == lob
    ]

    total_member_months = sum(
        result["member_months"] for result in lob_months
    )

    total_claims = sum(
        result["claim_count"] for result in lob_months
    )

    total_incurred = sum(
        result["incurred_claims"] for result in lob_months
    )

    total_paid = sum(
        result["paid_claims"] for result in lob_months
    )

    annual_pmpm = (
        total_incurred / total_member_months
        if total_member_months > 0 else 0
    )

    average_monthly_incurred = (
        total_incurred / len(lob_months)
        if lob_months else 0
    )

    result = {
        "line_of_business": lob,
        "total_member_months": round(total_member_months, 2),
        "total_claims": total_claims,
        "total_incurred": round(total_incurred, 2),
        "total_paid": round(total_paid, 2),
        "annual_claims_pmpm": round(annual_pmpm, 2),
        "average_monthly_incurred": round(
            average_monthly_incurred, 2
        )
    }

    annual_summary.append(result)

    print(f"\nLine of Business: {lob}")
    print(f"Total Member Months: {total_member_months:,.0f}")
    print(f"Total Claims: {total_claims:,}")
    print(f"Total Incurred: ${total_incurred:,.2f}")
    print(f"Total Paid: ${total_paid:,.2f}")
    print(f"Annual Claims PMPM: ${annual_pmpm:,.2f}")
    print(
        f"Average Monthly Incurred: "
        f"${average_monthly_incurred:,.2f}"
    )


# --------------------------------------------------
# 10. Export monthly and annual results
# --------------------------------------------------

print("\n\n3. EXPORTING TREND ANALYSIS RESULTS")
print("-" * 70)

export_csv(
    "monthly_claims_trends.csv",
    [
        "line_of_business",
        "month",
        "member_months",
        "claim_count",
        "incurred_claims",
        "paid_claims",
        "claims_pmpm",
        "incurred_change_from_prior_month",
        "incurred_change_percentage",
        "pmpm_change_from_prior_month",
        "pmpm_change_percentage"
    ],
    monthly_results
)

export_csv(
    "annual_claims_trend_summary.csv",
    [
        "line_of_business",
        "total_member_months",
        "total_claims",
        "total_incurred",
        "total_paid",
        "annual_claims_pmpm",
        "average_monthly_incurred"
    ],
    annual_summary
)


# --------------------------------------------------
# 11. Final summary
# --------------------------------------------------

print("\n" + "=" * 70)
print("MONTHLY TREND ANALYSIS COMPLETE")
print("=" * 70)

print(f"Monthly Records Analyzed: {len(monthly_results):,}")
print(f"Annual LOB Summaries: {len(annual_summary):,}")
print("\nTwo analytical CSV files generated successfully.")
print(f"Output Directory: {OUTPUT_DIR}")
