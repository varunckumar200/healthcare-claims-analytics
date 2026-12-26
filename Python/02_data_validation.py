
# Project: Healthcare Claims Analytics
# File: 02_data_validation.py
# Purpose: Validate synthetic healthcare insurance data

import csv
from collections import Counter
from datetime import datetime
from pathlib import Path

# --------------------------------------------------
# 1. Define project directories and expected counts
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"

EXPECTED_COUNTS = {
    "members": 2000,
    "enrollment": 24000,
    "claims": 30000
}

# --------------------------------------------------
# 2. Define a function to read CSV files
# --------------------------------------------------

def read_csv(filename):
    file_path = DATA_DIR / filename

    with open(file_path, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)


# --------------------------------------------------
# 3. Load the three datasets
# --------------------------------------------------

members = read_csv("members.csv")
enrollment = read_csv("member_enrollment.csv")
claims = read_csv("claims.csv")

print("=" * 60)
print("HEALTHCARE CLAIMS ANALYTICS - DATA VALIDATION")
print("=" * 60)

# --------------------------------------------------
# 4. Define validation reporting function
# --------------------------------------------------

passed = 0
failed = 0


def report_check(description, condition, details=""):
    global passed, failed

    if condition:
        passed += 1
        result = "PASS"
    else:
        failed += 1
        result = "FAIL"

    print(f"[{result}] {description}")

    if details:
        print(f"       {details}")


# --------------------------------------------------
# 5. Validate record counts
# --------------------------------------------------

print("\n1. RECORD COUNT VALIDATION")

report_check(
    "Members record count",
    len(members) == EXPECTED_COUNTS["members"],
    f"Found: {len(members):,}; Expected: {EXPECTED_COUNTS['members']:,}"
)

report_check(
    "Enrollment record count",
    len(enrollment) == EXPECTED_COUNTS["enrollment"],
    f"Found: {len(enrollment):,}; Expected: {EXPECTED_COUNTS['enrollment']:,}"
)

report_check(
    "Claims record count",
    len(claims) == EXPECTED_COUNTS["claims"],
    f"Found: {len(claims):,}; Expected: {EXPECTED_COUNTS['claims']:,}"
)

# --------------------------------------------------
# 6. Validate required fields
# --------------------------------------------------

print("\n2. REQUIRED FIELD VALIDATION")

def count_missing(records, fields):
    return sum(
        1
        for record in records
        for field in fields
        if not record[field].strip()
    )


report_check(
    "Required member fields",
    count_missing(members, ["member_id", "line_of_business", "state"]) == 0
)

report_check(
    "Required enrollment fields",
    count_missing(
        enrollment,
        ["member_id", "enrollment_month", "member_months"]
    ) == 0
)

report_check(
    "Required claims fields",
    count_missing(
        claims,
        [
            "claim_id",
            "member_id",
            "service_date",
            "service_category",
            "incurred_amount",
            "paid_amount",
            "claim_status"
        ]
    ) == 0
)

# --------------------------------------------------
# 7. Validate unique identifiers
# --------------------------------------------------

print("\n3. DUPLICATE RECORD VALIDATION")

member_ids = [record["member_id"] for record in members]
claim_ids = [record["claim_id"] for record in claims]

duplicate_members = len(member_ids) - len(set(member_ids))
duplicate_claims = len(claim_ids) - len(set(claim_ids))

enrollment_keys = [
    (record["member_id"], record["enrollment_month"])
    for record in enrollment
]

duplicate_enrollment = (
    len(enrollment_keys) - len(set(enrollment_keys))
)

report_check(
    "Unique member IDs",
    duplicate_members == 0,
    f"Duplicate IDs: {duplicate_members}"
)

report_check(
    "Unique claim IDs",
    duplicate_claims == 0,
    f"Duplicate IDs: {duplicate_claims}"
)

report_check(
    "Unique member-month enrollment records",
    duplicate_enrollment == 0,
    f"Duplicate records: {duplicate_enrollment}"
)

# --------------------------------------------------
# 8. Validate member relationships
# --------------------------------------------------

print("\n4. MEMBER RELATIONSHIP VALIDATION")

valid_member_ids = set(member_ids)

orphan_enrollment = sum(
    1 for record in enrollment
    if record["member_id"] not in valid_member_ids
)

orphan_claims = sum(
    1 for record in claims
    if record["member_id"] not in valid_member_ids
)

report_check(
    "Enrollment records reference valid members",
    orphan_enrollment == 0,
    f"Invalid references: {orphan_enrollment}"
)

report_check(
    "Claims reference valid members",
    orphan_claims == 0,
    f"Invalid references: {orphan_claims}"
)

# --------------------------------------------------
# 9. Validate enrollment data
# --------------------------------------------------

print("\n5. ENROLLMENT VALIDATION")

invalid_months = 0
invalid_member_months = 0

for record in enrollment:
    try:
        datetime.strptime(record["enrollment_month"], "%Y-%m")
    except ValueError:
        invalid_months += 1

    try:
        value = float(record["member_months"])

        if not 0 < value <= 1:
            invalid_member_months += 1

    except ValueError:
        invalid_member_months += 1

report_check(
    "Valid enrollment month format",
    invalid_months == 0,
    f"Invalid records: {invalid_months}"
)

report_check(
    "Member months greater than 0 and no more than 1",
    invalid_member_months == 0,
    f"Invalid records: {invalid_member_months}"
)

# --------------------------------------------------
# 10. Validate claims data
# --------------------------------------------------

print("\n6. CLAIMS VALIDATION")

invalid_service_dates = 0
invalid_paid_dates = 0
paid_before_service = 0
invalid_amounts = 0
negative_amounts = 0

for record in claims:

    try:
        service_date = datetime.strptime(
            record["service_date"], "%Y-%m-%d"
        )
    except ValueError:
        invalid_service_dates += 1
        service_date = None

    paid_date = None

    if record["paid_date"].strip():
        try:
            paid_date = datetime.strptime(
                record["paid_date"], "%Y-%m-%d"
            )
        except ValueError:
            invalid_paid_dates += 1

    if service_date and paid_date:
        if paid_date < service_date:
            paid_before_service += 1

    try:
        incurred = float(record["incurred_amount"])
        paid = float(record["paid_amount"])

        if incurred < 0 or paid < 0:
            negative_amounts += 1

    except ValueError:
        invalid_amounts += 1

report_check(
    "Valid claim service dates",
    invalid_service_dates == 0,
    f"Invalid dates: {invalid_service_dates}"
)

report_check(
    "Valid claim paid dates",
    invalid_paid_dates == 0,
    f"Invalid dates: {invalid_paid_dates}"
)

report_check(
    "Paid dates are not before service dates",
    paid_before_service == 0,
    f"Invalid records: {paid_before_service}"
)

report_check(
    "Valid numeric claim amounts",
    invalid_amounts == 0,
    f"Invalid records: {invalid_amounts}"
)

report_check(
    "Nonnegative incurred and paid amounts",
    negative_amounts == 0,
    f"Invalid records: {negative_amounts}"
)

# --------------------------------------------------
# 11. Review categorical distributions
# --------------------------------------------------

print("\n7. CATEGORY AND STATUS DISTRIBUTIONS")

print("\nMembers by line of business:")
for lob, count in sorted(
    Counter(record["line_of_business"] for record in members).items()
):
    print(f"{lob}: {count:,}")

print("\nClaims by status:")
for status, count in sorted(
    Counter(record["claim_status"] for record in claims).items()
):
    print(f"{status}: {count:,}")

print("\nClaims by service category:")
for category, count in sorted(
    Counter(record["service_category"] for record in claims).items()
):
    print(f"{category}: {count:,}")

# --------------------------------------------------
# 12. Final validation summary
# --------------------------------------------------

print("\n" + "=" * 60)
print("VALIDATION SUMMARY")
print("=" * 60)

print(f"Checks passed: {passed}")
print(f"Checks failed: {failed}")

if failed == 0:
    print("\nAll validation checks passed.")
else:
    print("\nSome validation checks failed. Review the results above.")
