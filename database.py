import sqlite3
from pathlib import Path


def get_db(database_path="coffee_shop.db"):
    """Open a SQLite connection and return rows that can be accessed by column name."""
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db(database_path="coffee_shop.db"):
    """Create all tables and insert sample menu products if the menu is empty."""
    db = get_db(database_path)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT,
            password_hash TEXT NOT NULL,
            is_admin INTEGER NOT NULL DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL CHECK(price >= 0),
            image TEXT,
            category TEXT NOT NULL,
            availability INTEGER NOT NULL DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            order_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            total_amount REAL NOT NULL,
            address TEXT NOT NULL,
            phone TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            FOREIGN KEY(user_id) REFERENCES users(user_id)
        );

        CREATE TABLE IF NOT EXISTS order_items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            unit_price REAL NOT NULL,
            FOREIGN KEY(order_id) REFERENCES orders(order_id),
            FOREIGN KEY(product_id) REFERENCES products(product_id)
        );

        CREATE TABLE IF NOT EXISTS messages (
            message_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL,
            sent_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # Upgrade an older database safely without deleting existing customers or orders.
    user_columns = [row[1] for row in db.execute("PRAGMA table_info(users)").fetchall()]
    if "is_admin" not in user_columns:
        db.execute("ALTER TABLE users ADD COLUMN is_admin INTEGER NOT NULL DEFAULT 0")

    count = db.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0:
        sample_products = [
            ("Espresso", "A rich, bold shot of freshly brewed coffee.", 300, "☕", "Coffee"),
            ("Cappuccino", "Espresso with steamed milk and a soft foam finish.", 450, "🥛", "Coffee"),
            ("Cafe Latte", "Smooth espresso blended with steamed milk.", 480, "🤎", "Coffee"),
            ("Mocha", "Chocolate, espresso and creamy steamed milk.", 520, "🍫", "Coffee"),
            ("Iced Coffee", "Chilled coffee served over ice.", 430, "🧊", "Cold Drinks"),
            ("Caramel Macchiato", "Espresso, milk and sweet caramel.", 550, "🍮", "Coffee"),
            ("Hot Chocolate", "A comforting cup of rich chocolate.", 400, "🍫", "Cold Drinks"),
            ("Chocolate Muffin", "A soft chocolate muffin baked fresh.", 250, "🧁", "Desserts"),
        ]
        db.executemany(
            """INSERT INTO products
               (product_name, description, price, image, category)
               VALUES (?, ?, ?, ?, ?)""",
            sample_products
        )

    db.commit()
    db.close()
