from getpass import getpass
from pathlib import Path
from werkzeug.security import generate_password_hash
from database import get_db, init_db


def main():
    database_path = str(Path(__file__).resolve().parent / "coffee_shop.db")
    init_db(database_path)
    print("\nBrew & Bloom - Create Owner Admin Account\n")
    name = input("Owner name: ").strip()
    email = input("Owner email: ").strip().lower()
    password = getpass("Admin password (at least 8 characters): ")
    confirm = getpass("Confirm admin password: ")

    if not name or not email or "@" not in email:
        print("Please enter a valid name and email address.")
        return
    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return
    if password != confirm:
        print("Passwords do not match.")
        return

    db = get_db(database_path)
    try:
        existing = db.execute("SELECT user_id FROM users WHERE email = ?", (email,)).fetchone()
        password_hash = generate_password_hash(password)
        if existing:
            db.execute(
                "UPDATE users SET is_admin = 1, password_hash = ? WHERE user_id = ?",
                (password_hash, existing["user_id"])
            )
            print("\nExisting account has been promoted to owner admin and its password updated.")
        else:
            db.execute(
                "INSERT INTO users (name, email, password_hash, is_admin) VALUES (?, ?, ?, 1)",
                (name, email, password_hash)
            )
            print("\nOwner admin account created successfully.")
        db.commit()
        print("Admin login page: http://127.0.0.1:5000/admin/login")
    finally:
        db.close()


if __name__ == "__main__":
    main()
