"""
Run this ONCE to create the coffee shop owner's admin account.
Command (Windows):  py create_admin.py
The account is saved in Module 3's database (module3_admin/admin.db).
"""
from getpass import getpass

from werkzeug.security import generate_password_hash

from module3_admin.database import get_db, init_db

init_db()
print("\nBrew & Bloom - Create Owner Admin Account\n")
name = input("Owner name: ").strip()
email = input("Owner email: ").strip().lower()
password = getpass("Password (at least 8 characters): ")

if not name or "@" not in email or len(password) < 8:
    print("Please enter a name, a valid email and a password of 8 or more characters.")
else:
    db = get_db()
    db.execute("DELETE FROM admins WHERE email = ?", (email,))   # replaces an old account with the same email
    db.execute(
        "INSERT INTO admins (name, email, password_hash) VALUES (?, ?, ?)",
        (name, email, generate_password_hash(password)),
    )
    db.commit()
    db.close()
    print("Admin account is ready. Log in at http://127.0.0.1:5000/admin/login")
