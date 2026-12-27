
# Project: Healthcare Claims Analytics
# File: 13_numpy_claims_statistics.py
# Purpose: Demonstrate NumPy-based descriptive statistics
#          for healthcare claims by line of business.
# Author: Varun Kumar

import csv
import numpy as np
from pathlib import Path


# --------------------------------------------------
# 1. Define project directories
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "outputs"

CLAIMS_FILE = DATA_DIR / "claims.csv"
MEMBERS_FILE = DATA_DIR / "members.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "numpy_claims_statistics.csv"


# --------------------------------------------------
# 2. Load member and claims data
# --------------------------------------------------

member_lob = {}

with open(MEMBERS_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        member_id = row["member_id"]

        if member_id in member_lob:
            raise ValueError(f"Duplicate member ID: {member_id}")

        member_lob[member_id] = row["line_of_business"]


claims_by_lob = {}

with open(CLAIMS_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        member_id = row["member_id"]

        if member_id not in member_lob:
            raise ValueError(f"Unmatched member ID: {member_id}")

        line_of_business = member_lob[member_id]
        incurred_amount = float(row["incurred_amount"])

        if incurred_amount < 0:
            raise ValueError("Negative incurred claim amount detected.")

        claims_by_lob.setdefault(line_of_business, []).append(
            incurred_amount
        )


# --------------------------------------------------
# 3. Calculate NumPy descriptive statistics
# --------------------------------------------------

results = []

for line_of_business, amounts in sorted(claims_by_lob.items()):

    claim_amounts = np.array(amounts, dtype=float)

    statistics = {
        "line_of_business": line_of_business,
        "claim_count": len(claim_amounts),
        "total_incurred": np.sum(claim_amounts),
        "mean_incurred": np.mean(claim_amounts),
        "median_incurred": np.median(claim_amounts),
        "standard_deviation": np.std(claim_amounts, ddof=0),
        "minimum_incurred": np.min(claim_amounts),
        "25th_percentile": np.percentile(claim_amounts, 25),
        "75th_percentile": np.percentile(claim_amounts, 75),
        "90th_percentile": np.percentile(claim_amounts, 90),
        "maximum_incurred": np.max(claim_amounts)
    }

    results.append(statistics)


# --------------------------------------------------
# 4. Validate analytical results
# --------------------------------------------------

if len(results) != 3:
    raise ValueError("Expected three lines of business.")

for result in results:

    if result["claim_count"] <= 0:
        raise ValueError("Invalid claim count.")

    if not np.all(np.isfinite([
        result["total_incurred"],
        result["mean_incurred"],
        result["median_incurred"],
        result["standard_deviation"],
        result["minimum_incurred"],
        result["25th_percentile"],
        result["75th_percentile"],
        result["90th_percentile"],
        result["maximum_incurred"]
    ])):
        raise ValueError("Non-finite statistical result detected.")

    if result["minimum_incurred"] > result["median_incurred"]:
        raise ValueError("Minimum exceeds median.")

    if result["median_incurred"] > result["maximum_incurred"]:
        raise ValueError("Median exceeds maximum.")


# --------------------------------------------------
# 5. Export results to CSV
# --------------------------------------------------

fieldnames = list(results[0].keys())

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()

    for result in results:
        writer.writerow({
            key: round(value, 2) if isinstance(value, (int, float, np.number))
            and key != "claim_count" else value
            for key, value in result.items()
        })


# --------------------------------------------------
# 6. Display analytical results
# --------------------------------------------------

print("=" * 100)
print("NUMPY HEALTHCARE CLAIMS DESCRIPTIVE STATISTICS")
print("=" * 100)

for result in results:

    print(f"\nLINE OF BUSINESS: {result['line_of_business']}")
    print("-" * 100)

    print(f"Claim Count: {result['claim_count']:,}")
    print(f"Total Incurred: ${result['total_incurred']:,.2f}")
    print(f"Mean Incurred: ${result['mean_incurred']:,.2f}")
    print(f"Median Incurred: ${result['median_incurred']:,.2f}")
    print(f"Standard Deviation: ${result['standard_deviation']:,.2f}")
    print(f"Minimum Incurred: ${result['minimum_incurred']:,.2f}")
    print(f"25th Percentile: ${result['25th_percentile']:,.2f}")
    print(f"75th Percentile: ${result['75th_percentile']:,.2f}")
    print(f"90th Percentile: ${result['90th_percentile']:,.2f}")
    print(f"Maximum Incurred: ${result['maximum_incurred']:,.2f}")


# --------------------------------------------------
# 7. Final validation summary
# --------------------------------------------------

total_claims = sum(result["claim_count"] for result in results)

print("\n" + "=" * 100)
print("VALIDATION")
print("=" * 100)

print(f"Lines of business analyzed: {len(results)}")
print(f"Total claims analyzed: {total_claims:,}")
print("All statistical validation checks passed.")
print(f"\nOutput saved to: {OUTPUT_FILE}")
print("\nVALIDATION PASSED")
