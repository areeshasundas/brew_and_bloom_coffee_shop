"""
Run this ONCE to make the coffee shop owner account.
Command (Windows):  py create_admin.py
The owner then logs in on the normal Login page and sees the Owner pages.
"""
from getpass import getpass

from werkzeug.security import generate_password_hash

from module1_shop.database import get_db, init_db

init_db()
print("\nBrew & Bloom - Create Owner Account\n")
name = input("Owner name: ").strip()
email = input("Owner email: ").strip().lower()
password = getpass("Password (at least 8 characters): ")

if not name or "@" not in email or len(password) < 8:
    print("Invalid details. Please run the file again.")
else:
    db = get_db()
    db.execute("DELETE FROM users WHERE email = ?", (email,))
    db.execute(
        "INSERT INTO users (name, email, password_hash, is_admin) VALUES (?, ?, ?, 1)",
        (name, email, generate_password_hash(password)),
    )
    db.commit()
    db.close()
    print("Owner account is ready. Log in at http://127.0.0.1:5000/account")
