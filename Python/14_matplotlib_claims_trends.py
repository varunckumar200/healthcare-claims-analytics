
# Project: Healthcare Claims Analytics
# File: 14_matplotlib_claims_trends.py
# Purpose: Visualize monthly incurred claims PMPM by line of business.
# Author: Varun Kumar

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


# --------------------------------------------------
# 1. Define project directories
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. Load member line-of-business information
# --------------------------------------------------

member_lob = {}

with open(DATA_DIR / "members.csv", "r", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        member_id = row["member_id"]

        if member_id in member_lob:
            raise ValueError(f"Duplicate member ID: {member_id}")

        member_lob[member_id] = row["line_of_business"]


# --------------------------------------------------
# 3. Calculate monthly member months by LOB
# --------------------------------------------------

member_months = defaultdict(float)

with open(DATA_DIR / "member_enrollment.csv", "r", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        member_id = row["member_id"]

        if member_id not in member_lob:
            raise ValueError(f"Unknown member ID: {member_id}")

        line_of_business = member_lob[member_id]
        enrollment_month = row["enrollment_month"]
        months = float(row["member_months"])

        member_months[(line_of_business, enrollment_month)] += months


# --------------------------------------------------
# 4. Calculate monthly incurred claims by LOB
# --------------------------------------------------

monthly_claims = defaultdict(float)
claim_counts = defaultdict(int)

with open(DATA_DIR / "claims.csv", "r", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        member_id = row["member_id"]

        if member_id not in member_lob:
            raise ValueError(f"Unknown member ID: {member_id}")

        line_of_business = member_lob[member_id]
        service_month = row["service_date"][:7]
        incurred_amount = float(row["incurred_amount"])

        monthly_claims[(line_of_business, service_month)] += incurred_amount
        claim_counts[(line_of_business, service_month)] += 1


# --------------------------------------------------
# 5. Calculate monthly incurred PMPM
# --------------------------------------------------

lines_of_business = sorted(member_lob_lob for member_lob_lob in set(member_lob.values()))

months = sorted({
    month
    for _, month in member_months
})

monthly_pmpm = {}

for line_of_business in lines_of_business:
    for month in months:
        exposure = member_months[(line_of_business, month)]
        incurred = monthly_claims[(line_of_business, month)]

        if exposure <= 0:
            raise ValueError(
                f"Invalid member months for {line_of_business}, {month}"
            )

        monthly_pmpm[(line_of_business, month)] = incurred / exposure


# --------------------------------------------------
# 6. Validate calculations
# --------------------------------------------------

total_claim_count = sum(claim_counts.values())
total_incurred = sum(monthly_claims.values())

if total_claim_count != 30000:
    raise ValueError(
        f"Expected 30,000 claims; found {total_claim_count}"
    )

if len(monthly_pmpm) != 36:
    raise ValueError(
        f"Expected 36 LOB/month combinations; found {len(monthly_pmpm)}"
    )

if abs(total_incurred - 150685239.35) > 0.01:
    raise ValueError(
        f"Unexpected total incurred amount: {total_incurred:,.2f}"
    )

print("VALIDATION PASSED")
print(f"Total claims: {total_claim_count:,}")
print(f"Total incurred claims: ${total_incurred:,.2f}")
print(f"LOB/month combinations: {len(monthly_pmpm)}")


# --------------------------------------------------
# 7. Create monthly PMPM line chart
# --------------------------------------------------

fig, ax = plt.subplots(figsize=(11, 6))

for line_of_business in lines_of_business:
    values = [
        monthly_pmpm[(line_of_business, month)]
        for month in months
    ]

    ax.plot(
        months,
        values,
        marker="o",
        linewidth=2,
        label=line_of_business
    )

ax.set_title(
    "Monthly Incurred Claims PMPM by Line of Business",
    fontsize=14
)

ax.set_xlabel("Service Month")
ax.set_ylabel("Incurred Claims PMPM ($)")

ax.grid(True, alpha=0.3)
ax.legend(title="Line of Business")

plt.xticks(rotation=45)
plt.tight_layout()


# --------------------------------------------------
# 8. Save chart
# --------------------------------------------------

output_file = OUTPUT_DIR / "matplotlib_monthly_incurred_pmpm.png"

plt.savefig(output_file, dpi=300, bbox_inches="tight")
plt.close(fig)

print(f"\nChart successfully saved to: {output_file}")
