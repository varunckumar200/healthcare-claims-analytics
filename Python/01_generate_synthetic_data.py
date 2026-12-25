
# Project: Healthcare Claims Analytics
# Purpose: Generate synthetic healthcare insurance data

import csv
import random
from datetime import date, timedelta
from pathlib import Path

# Define project directories
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

# Create data directory if it does not exist
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Make results reproducible
random.seed(42)

print("Healthcare data generation started.")

# Set project parameters
NUM_MEMBERS = 2000

# Define lines of business and states
lines_of_business = [
    "Medicaid",
    "Medicare Advantage",
    "Commercial"
]

states = ["NV", "FL", "TX", "GA", "NY", "CA", "AZ", "OH"]

# Create member records
members = []

for member_id in range(1001, 1001 + NUM_MEMBERS):
    line_of_business = random.choice(lines_of_business)
    state = random.choice(states)

    members.append({
        "member_id": member_id,
        "line_of_business": line_of_business,
        "state": state
    })

print(f"Generated {len(members)} members.")

# Generate monthly enrollment records
enrollment = []

months = [
    "2025-01", "2025-02", "2025-03",
    "2025-04", "2025-05", "2025-06",
    "2025-07", "2025-08", "2025-09",
    "2025-10", "2025-11", "2025-12"
]

for member in members:
    for month in months:
        enrollment.append({
            "member_id": member["member_id"],
            "enrollment_month": month,
            "member_months": 1
        })

print(f"Generated {len(enrollment)} enrollment records.")

# Generate synthetic healthcare claims
claims = []

service_categories = [
    "Inpatient",
    "Outpatient",
    "Professional",
    "Pharmacy"
]

for claim_id in range(5001, 35001):
    member = random.choice(members)

    service_date = date(2025, 1, 1) + timedelta(
        days=random.randint(0, 364)
    )

    incurred_amount = round(
        random.uniform(50, 10000), 2
    )

    claim_status = random.choices(
        ["Paid", "Pending"],
        weights=[85, 15]
    )[0]

    if claim_status == "Paid":
        paid_amount = incurred_amount
        paid_date = service_date + timedelta(
            days=random.randint(15, 180)
        )
        paid_date = paid_date.isoformat()
    else:
        paid_amount = 0
        paid_date = ""

    claims.append({
        "claim_id": claim_id,
        "member_id": member["member_id"],
        "service_date": service_date.isoformat(),
        "paid_date": paid_date,
        "service_category": random.choice(service_categories),
        "incurred_amount": incurred_amount,
        "paid_amount": paid_amount,
        "claim_status": claim_status
    })

print(f"Generated {len(claims)} claims.")

# Export synthetic datasets to CSV files

with open(DATA_DIR / "members.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=members[0].keys())
    writer.writeheader()
    writer.writerows(members)

with open(DATA_DIR / "member_enrollment.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=enrollment[0].keys())
    writer.writeheader()
    writer.writerows(enrollment)

with open(DATA_DIR / "claims.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=claims[0].keys())
    writer.writeheader()
    writer.writerows(claims)

print("All three CSV files successfully exported.")
print(f"Output directory: {DATA_DIR}")
