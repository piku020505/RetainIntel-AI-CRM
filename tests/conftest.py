"""
Shared pytest fixtures.

`test_db` builds a tiny SQLite database against the project's *real*
schema.sql (not a hand-rolled mock schema) and seeds a handful of rows
covering each risk tier. This means the endpoint tests below are
exercising the actual queries in backend/main.py against real table
structure, not a simplified stand-in — if someone changes schema.sql
without updating a query, these tests will catch it.
"""

import os
import sqlite3
import sys

import pytest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_PATH = os.path.join(PROJECT_ROOT, "database", "schema.sql")

sys.path.insert(0, os.path.join(PROJECT_ROOT, "backend"))


@pytest.fixture()
def test_db(tmp_path, monkeypatch):
    """Creates a fresh SQLite DB file from schema.sql, seeds sample rows,
    and points backend.main's DB_PATH at it for the duration of the test."""
    db_path = tmp_path / "test_crm.db"
    conn = sqlite3.connect(db_path)
    with open(SCHEMA_PATH) as f:
        conn.executescript(f.read())

    conn.execute("""
        INSERT INTO employees (employee_id, first_name, last_name, email, department, hire_date)
        VALUES (1, 'Asha', 'Rao', 'asha.rao@example.com', 'Customer Success', '2023-01-15')
    """)

    customers = [
        (1, 'Priya', 'Nair', 'priya.nair@example.com', 'Active', 1),
        (2, 'Rohan', 'Verma', 'rohan.verma@example.com', 'Active', 1),
        (3, 'Kabir', 'Shah', 'kabir.shah@example.com', 'Churned', 1),
    ]
    for cid, fn, ln, email, status, csm in customers:
        conn.execute("""
            INSERT INTO customers (customer_id, first_name, last_name, email, join_date, status, assigned_csm_id)
            VALUES (?, ?, ?, ?, '2024-06-01', ?, ?)
        """, (cid, fn, ln, email, status, csm))

    subscriptions = [
        (1, 1, 'Pro', 'Active', 49.0, '2024-06-01', 12),
        (2, 2, 'Basic', 'Active', 19.0, '2024-08-01', 6),
        (3, 3, 'Enterprise', 'Cancelled', 199.0, '2023-01-01', 24),
    ]
    for sid, cid, plan, status, price, start, tenure in subscriptions:
        conn.execute("""
            INSERT INTO subscriptions (subscription_id, customer_id, plan_name, status, monthly_price, start_date, tenure_months)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (sid, cid, plan, status, price, start, tenure))

    conn.execute("""
        INSERT INTO orders (order_id, customer_id, order_date, total_amount, status)
        VALUES (1, 1, '2024-07-01', 500.0, 'Completed')
    """)

    # customer_risk_profiles isn't in schema.sql — it's created at runtime
    # by scripts/retention_engine.py after the ML model scores customers.
    # Mirror that here so tests don't depend on running the ML pipeline.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS customer_risk_profiles (
            customer_id INTEGER PRIMARY KEY,
            churn_probability REAL,
            risk_tier TEXT,
            recommended_action TEXT,
            retention_offer TEXT,
            expected_benefit TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
    """)

    risk_profiles = [
        (1, 0.78, 'High', 'CSM VIP Intervention', 'Complimentary 3-Month Plan Upgrade', 'High LTV account save'),
        (2, 0.20, 'Low', 'Standard Nurture', 'Regular product newsletters', 'None'),
    ]
    for cid, prob, tier, action, offer, benefit in risk_profiles:
        conn.execute("""
            INSERT INTO customer_risk_profiles (customer_id, churn_probability, risk_tier, recommended_action, retention_offer, expected_benefit)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (cid, prob, tier, action, offer, benefit))

    conn.commit()
    conn.close()

    import main as backend_main
    monkeypatch.setattr(backend_main, "DB_PATH", str(db_path))

    return db_path
