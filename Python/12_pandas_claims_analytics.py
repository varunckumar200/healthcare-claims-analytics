
# Project: Healthcare Claims Analytics
# File: 12_pandas_claims_analytics.py
# Purpose: Demonstrate pandas-based healthcare claims analytics,
#          including claims PMPM, utilization, and financial metrics.
# Author: Varun Kumar

import pandas as pd
from pathlib import Path


# --------------------------------------------------
# 1. Define project directories
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "outputs"

MEMBERS_FILE = DATA_DIR / "members.csv"
ENROLLMENT_FILE = DATA_DIR / "member_enrollment.csv"
CLAIMS_FILE = DATA_DIR / "claims.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "pandas_claims_analytics.csv"


# --------------------------------------------------
# 2. Load source data into pandas DataFrames
# --------------------------------------------------

members = pd.read_csv(MEMBERS_FILE)

enrollment = pd.read_csv(ENROLLMENT_FILE)

claims = pd.read_csv(CLAIMS_FILE)


# --------------------------------------------------
# 3. Validate source data
# --------------------------------------------------

required_member_columns = {
    "member_id",
    "line_of_business",
    "state"
}

required_enrollment_columns = {
    "member_id",
    "enrollment_month",
    "member_months"
}

required_claim_columns = {
    "claim_id",
    "member_id",
    "service_date",
    "incurred_amount",
    "paid_amount",
    "claim_status"
}

if not required_member_columns.issubset(members.columns):
    raise ValueError("Missing required member columns.")

if not required_enrollment_columns.issubset(enrollment.columns):
    raise ValueError("Missing required enrollment columns.")

if not required_claim_columns.issubset(claims.columns):
    raise ValueError("Missing required claims columns.")

if members["member_id"].duplicated().any():
    raise ValueError("Duplicate member IDs detected.")

if claims["claim_id"].duplicated().any():
    raise ValueError("Duplicate claim IDs detected.")


# --------------------------------------------------
# 4. Calculate member months by line of business
# --------------------------------------------------

enrollment_analysis = enrollment.merge(
    members[["member_id", "line_of_business"]],
    on="member_id",
    how="left",
    validate="many_to_one"
)

if enrollment_analysis["line_of_business"].isna().any():
    raise ValueError("Enrollment records contain unmatched members.")

member_months = (
    enrollment_analysis
    .groupby("line_of_business", as_index=False)
    .agg(
        member_months=("member_months", "sum")
    )
)


# --------------------------------------------------
# 5. Attach line of business to claims
# --------------------------------------------------

claims_analysis = claims.merge(
    members[["member_id", "line_of_business"]],
    on="member_id",
    how="left",
    validate="many_to_one"
)

if claims_analysis["line_of_business"].isna().any():
    raise ValueError("Claims records contain unmatched members.")


# --------------------------------------------------
# 6. Aggregate claims financial performance
# --------------------------------------------------

claims_summary = (
    claims_analysis
    .groupby("line_of_business", as_index=False)
    .agg(
        claim_count=("claim_id", "count"),
        incurred_amount=("incurred_amount", "sum"),
        paid_amount=("paid_amount", "sum"),
        average_incurred_per_claim=("incurred_amount", "mean"),
        pending_claims=(
            "claim_status",
            lambda values: (values == "Pending").sum()
        )
    )
)


# --------------------------------------------------
# 7. Combine claims and enrollment summaries
# --------------------------------------------------

results = claims_summary.merge(
    member_months,
    on="line_of_business",
    how="inner",
    validate="one_to_one"
)


# --------------------------------------------------
# 8. Calculate actuarial performance metrics
# --------------------------------------------------

results["incurred_pmpm"] = (
    results["incurred_amount"] / results["member_months"]
)

results["paid_pmpm"] = (
    results["paid_amount"] / results["member_months"]
)

results["claims_per_1000_member_months"] = (
    results["claim_count"]
    / results["member_months"]
    * 1000
)

results["paid_to_incurred_percentage"] = (
    results["paid_amount"]
    / results["incurred_amount"]
    * 100
)


# --------------------------------------------------
# 9. Round financial and actuarial metrics
# --------------------------------------------------

numeric_columns = [
    "incurred_amount",
    "paid_amount",
    "average_incurred_per_claim",
    "incurred_pmpm",
    "paid_pmpm",
    "claims_per_1000_member_months",
    "paid_to_incurred_percentage"
]

results[numeric_columns] = results[numeric_columns].round(2)


# --------------------------------------------------
# 10. Export results
# --------------------------------------------------

results.to_csv(
    OUTPUT_FILE,
    index=False
)


# --------------------------------------------------
# 11. Display results
# --------------------------------------------------

print("=" * 100)
print("PANDAS HEALTHCARE CLAIMS ANALYTICS")
print("=" * 100)

print("\nCLAIMS FINANCIAL PERFORMANCE BY LINE OF BUSINESS\n")

print(
    results.to_string(
        index=False,
        formatters={
            "incurred_amount": "${:,.2f}".format,
            "paid_amount": "${:,.2f}".format,
            "average_incurred_per_claim": "${:,.2f}".format,
            "incurred_pmpm": "${:,.2f}".format,
            "paid_pmpm": "${:,.2f}".format,
            "claims_per_1000_member_months": "{:,.2f}".format,
            "paid_to_incurred_percentage": "{:,.2f}%".format
        }
    )
)

print("\nVALIDATION")
print("-" * 100)

print(f"Members loaded: {len(members):,}")
print(f"Enrollment records loaded: {len(enrollment):,}")
print(f"Claims loaded: {len(claims):,}")
print(f"Lines of business analyzed: {len(results)}")

if len(results) != 3:
    raise ValueError("Expected three lines of business.")

if results["member_months"].isna().any():
    raise ValueError("Missing member-month totals.")

if (results["member_months"] <= 0).any():
    raise ValueError("Invalid member-month totals.")

if (results["incurred_amount"] <= 0).any():
    raise ValueError("Invalid incurred claims totals.")

print("All validation checks passed.")
print(f"\nOutput saved to: {OUTPUT_FILE}")
print("\nVALIDATION PASSED")
