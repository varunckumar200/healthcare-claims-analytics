
# Project: Healthcare Claims Analytics
# File: 15_openpyxl_claims_report.py
# Purpose: Create a formatted Excel claims analytics report.
# Author: Varun Kumar

import csv
from collections import defaultdict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter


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
# 3. Calculate member months by LOB
# --------------------------------------------------

member_months = defaultdict(float)

with open(DATA_DIR / "member_enrollment.csv", "r", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        member_id = row["member_id"]

        if member_id not in member_lob:
            raise ValueError(f"Unknown member ID: {member_id}")

        lob = member_lob[member_id]
        member_months[lob] += float(row["member_months"])


# --------------------------------------------------
# 4. Calculate claims metrics by LOB
# --------------------------------------------------

claims_summary = defaultdict(
    lambda: {
        "claim_count": 0,
        "incurred_amount": 0.0,
        "paid_amount": 0.0,
        "pending_claims": 0
    }
)

with open(DATA_DIR / "claims.csv", "r", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        member_id = row["member_id"]

        if member_id not in member_lob:
            raise ValueError(f"Unknown member ID: {member_id}")

        lob = member_lob[member_id]
        incurred = float(row["incurred_amount"])
        paid = float(row["paid_amount"])

        claims_summary[lob]["claim_count"] += 1
        claims_summary[lob]["incurred_amount"] += incurred
        claims_summary[lob]["paid_amount"] += paid

        if row["claim_status"] == "Pending":
            claims_summary[lob]["pending_claims"] += 1


# --------------------------------------------------
# 5. Create Excel workbook
# --------------------------------------------------

workbook = Workbook()
worksheet = workbook.active
worksheet.title = "Claims Summary"

worksheet.append(["HEALTHCARE CLAIMS ANALYTICS"])
worksheet.merge_cells("A1:I1")

worksheet.append([
    "Line of Business",
    "Claim Count",
    "Member Months",
    "Incurred Claims",
    "Paid Claims",
    "Average Incurred per Claim",
    "Incurred PMPM",
    "Paid PMPM",
    "Pending Claims"
])


# --------------------------------------------------
# 6. Populate Excel report
# --------------------------------------------------

lines_of_business = sorted(claims_summary.keys())

for lob in lines_of_business:
    metrics = claims_summary[lob]
    exposure = member_months[lob]

    if exposure <= 0:
        raise ValueError(f"Invalid member months for {lob}")

    claim_count = metrics["claim_count"]
    incurred = metrics["incurred_amount"]
    paid = metrics["paid_amount"]
    pending = metrics["pending_claims"]

    worksheet.append([
        lob,
        claim_count,
        exposure,
        incurred,
        paid,
        incurred / claim_count,
        incurred / exposure,
        paid / exposure,
        pending
    ])


# --------------------------------------------------
# 7. Format workbook
# --------------------------------------------------

title_fill = PatternFill(
    fill_type="solid",
    fgColor="1F4E78"
)

header_fill = PatternFill(
    fill_type="solid",
    fgColor="D9EAF7"
)

worksheet["A1"].font = Font(
    bold=True,
    color="FFFFFF",
    size=14
)

worksheet["A1"].fill = title_fill
worksheet["A1"].alignment = Alignment(horizontal="center")

for cell in worksheet[2]:
    cell.font = Font(bold=True)
    cell.fill = header_fill
    cell.alignment = Alignment(
        horizontal="center",
        vertical="center",
        wrap_text=True
    )

thin_border = Border(
    bottom=Side(style="thin", color="D9D9D9")
)

for row in worksheet.iter_rows(
    min_row=2,
    max_row=worksheet.max_row
):
    for cell in row:
        cell.border = thin_border

for row in range(3, worksheet.max_row + 1):
    worksheet.cell(row, 2).number_format = "#,##0"
    worksheet.cell(row, 3).number_format = "#,##0.00"

    for column in [4, 5, 6, 7, 8]:
        worksheet.cell(row, column).number_format = '$#,##0.00'

    worksheet.cell(row, 9).number_format = "#,##0"

column_widths = {
    "A": 22,
    "B": 14,
    "C": 16,
    "D": 20,
    "E": 20,
    "F": 28,
    "G": 16,
    "H": 16,
    "I": 16
}

for column, width in column_widths.items():
    worksheet.column_dimensions[column].width = width

worksheet.freeze_panes = "A3"
worksheet.auto_filter.ref = f"A2:I{worksheet.max_row}"


# --------------------------------------------------
# 8. Validate report calculations
# --------------------------------------------------

total_claims = sum(
    metrics["claim_count"]
    for metrics in claims_summary.values()
)

total_incurred = sum(
    metrics["incurred_amount"]
    for metrics in claims_summary.values()
)

total_member_months = sum(member_months.values())

if total_claims != 30000:
    raise ValueError(f"Expected 30,000 claims; found {total_claims}")

if abs(total_incurred - 150685239.35) > 0.01:
    raise ValueError(
        f"Unexpected incurred total: ${total_incurred:,.2f}"
    )

if abs(total_member_months - 24000) > 0.01:
    raise ValueError(
        f"Unexpected member months: {total_member_months:,.2f}"
    )


# --------------------------------------------------
# 9. Save Excel workbook
# --------------------------------------------------

output_file = OUTPUT_DIR / "openpyxl_claims_report.xlsx"

workbook.save(output_file)

print("VALIDATION PASSED")
print(f"Total claims: {total_claims:,}")
print(f"Total incurred claims: ${total_incurred:,.2f}")
print(f"Total member months: {total_member_months:,.0f}")
print(f"Lines of business: {len(lines_of_business)}")
print(f"\nExcel report successfully saved to: {output_file}")
