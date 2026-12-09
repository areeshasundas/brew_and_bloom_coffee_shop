"""
MODULE 1 DATABASE - Customers (Member 1)
Database file : module1_customers/customers.db
Table         : users (customer accounts)
"""
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "customers.db")


def get_db():
    """Open the customers database. Rows can be read by name, e.g. row["email"]."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """Create the users table the first time the website starts."""
    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT NOT NULL,
            email         TEXT NOT NULL UNIQUE,
            phone         TEXT,
            password_hash TEXT NOT NULL,
            created_at    TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    db.commit()
    db.close()
