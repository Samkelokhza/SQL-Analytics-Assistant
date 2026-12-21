"""SQLite setup and seed data."""

import sqlite3

SCHEMA_SQL = """
CREATE TABLE business_units (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    region TEXT NOT NULL
);

CREATE TABLE policies (
    id INTEGER PRIMARY KEY,
    policy_number TEXT NOT NULL,
    business_unit_id INTEGER NOT NULL,
    policy_type TEXT NOT NULL,
    premium REAL NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    FOREIGN KEY (business_unit_id) REFERENCES business_units(id)
);

CREATE TABLE claims (
    id INTEGER PRIMARY KEY,
    claim_number TEXT NOT NULL,
    policy_id INTEGER NOT NULL,
    claim_date TEXT NOT NULL,
    claim_amount REAL NOT NULL,
    status TEXT NOT NULL,
    description TEXT,
    FOREIGN KEY (policy_id) REFERENCES policies(id)
);

CREATE TABLE invoices (
    id INTEGER PRIMARY KEY,
    invoice_number TEXT NOT NULL,
    business_unit_id INTEGER NOT NULL,
    invoice_date TEXT NOT NULL,
    amount REAL NOT NULL,
    status TEXT NOT NULL,
    FOREIGN KEY (business_unit_id) REFERENCES business_units(id)
);
"""

SEED_SQL = """
INSERT INTO business_units (id, name, region) VALUES
(1, 'North America', 'NA'),
(2, 'Europe', 'EU'),
(3, 'Asia Pacific', 'APAC');

INSERT INTO policies (id, policy_number, business_unit_id, policy_type, premium, start_date, end_date) VALUES
(1, 'POL-1001', 1, 'auto', 1200.00, '2025-01-01', '2025-12-31'),
(2, 'POL-1002', 1, 'home', 2400.00, '2025-01-01', '2025-12-31'),
(3, 'POL-1003', 2, 'auto', 1100.00, '2025-01-01', '2025-12-31'),
(4, 'POL-1004', 2, 'commercial', 8500.00, '2025-03-01', '2026-02-28'),
(5, 'POL-1005', 3, 'home', 1900.00, '2025-01-01', '2025-12-31'),
(6, 'POL-1006', 3, 'commercial', 7200.00, '2025-06-01', '2026-05-31');

INSERT INTO claims (id, claim_number, policy_id, claim_date, claim_amount, status, description) VALUES
(1, 'CLM-001', 1, '2025-02-15', 1500.00, 'closed', 'Minor collision'),
(2, 'CLM-002', 1, '2025-05-20', 3200.00, 'closed', 'Windshield replacement'),
(3, 'CLM-003', 2, '2025-04-10', 12000.00, 'open', 'Water damage'),
(4, 'CLM-004', 3, '2025-03-05', 2800.00, 'closed', 'Rear-end collision'),
(5, 'CLM-005', 4, '2025-07-12', 45000.00, 'open', 'Fire damage - warehouse'),
(6, 'CLM-006', 5, '2025-06-18', 6500.00, 'closed', 'Storm damage'),
(7, 'CLM-007', 6, '2025-08-22', 28000.00, 'open', 'Equipment breakdown'),
(8, 'CLM-008', 2, '2025-09-01', 9000.00, 'denied', 'Claim denied - pre-existing');

INSERT INTO invoices (id, invoice_number, business_unit_id, invoice_date, amount, status) VALUES
(1, 'INV-001', 1, '2025-01-15', 5000.00, 'paid'),
(2, 'INV-002', 1, '2025-04-15', 7500.00, 'paid'),
(3, 'INV-003', 2, '2025-02-10', 6200.00, 'paid'),
(4, 'INV-004', 2, '2025-05-10', 8100.00, 'overdue'),
(5, 'INV-005', 3, '2025-03-20', 4300.00, 'paid'),
(6, 'INV-006', 3, '2025-06-20', 9900.00, 'pending');
"""


def create_db(path: str = ":memory:") -> sqlite3.Connection:
    """Create a SQLite connection with schema and seed data loaded."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA_SQL)
    conn.executescript(SEED_SQL)
    conn.commit()
    return conn
