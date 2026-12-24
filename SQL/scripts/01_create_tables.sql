-- Project: Integrated Health Insurance Claims Analytics
-- Purpose: Create foundational tables for healthcare claims analysis
-- Database: SQLite

-- 1. Create member enrollment table
CREATE TABLE members (
    member_id INTEGER PRIMARY KEY,
    line_of_business TEXT NOT NULL,
    state TEXT NOT NULL,
    enrollment_month TEXT NOT NULL,
    member_months INTEGER NOT NULL
);

-- 2. Create healthcare claims table
CREATE TABLE claims (
    claim_id INTEGER PRIMARY KEY,
    member_id INTEGER NOT NULL,
    service_date TEXT NOT NULL,
    paid_date TEXT,
    service_category TEXT NOT NULL,
    incurred_amount REAL NOT NULL,
    paid_amount REAL NOT NULL,
    claim_status TEXT NOT NULL,
    FOREIGN KEY (member_id) REFERENCES members(member_id)
);
