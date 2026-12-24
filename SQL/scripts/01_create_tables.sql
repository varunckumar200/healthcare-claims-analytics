-- Project: Integrated Health Insurance Claims Analytics
-- Purpose: Create tables for members, enrollment, and healthcare claims
-- Database: SQLite

PRAGMA foreign_keys = ON;

-- 1. Member information: one row per member
CREATE TABLE IF NOT EXISTS members (
    member_id INTEGER PRIMARY KEY,
    line_of_business TEXT NOT NULL
        CHECK (line_of_business IN (
            'Medicaid',
            'Medicare Advantage',
            'Commercial'
        )),
    state TEXT NOT NULL
);

-- 2. Monthly enrollment: one row per member per month
CREATE TABLE IF NOT EXISTS member_enrollment (
    member_id INTEGER NOT NULL,
    enrollment_month TEXT NOT NULL,
    member_months REAL NOT NULL
        CHECK (member_months > 0 AND member_months <= 1),
    PRIMARY KEY (member_id, enrollment_month),
    FOREIGN KEY (member_id) REFERENCES members(member_id)
);

-- 3. Healthcare claims: one row per claim
CREATE TABLE IF NOT EXISTS claims (
    claim_id INTEGER PRIMARY KEY,
    member_id INTEGER NOT NULL,
    service_date TEXT NOT NULL,
    paid_date TEXT,
    service_category TEXT NOT NULL,
    incurred_amount REAL NOT NULL,
    paid_amount REAL NOT NULL,
    claim_status TEXT NOT NULL
        CHECK (claim_status IN ('Paid', 'Pending')),
    FOREIGN KEY (member_id) REFERENCES members(member_id)
);
