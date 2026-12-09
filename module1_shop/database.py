"""
MODULE 1 DATABASE - Shop & Orders (Member 1)
Database file : module1_shop/shop.db
Tables        : users, products, orders, order_items
"""
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "shop.db")


def get_db():
    """Open the shop database. Rows can be read by name, e.g. row["price"]."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """Create the tables and add the menu the first time the website starts."""
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT NOT NULL,
            email         TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            is_admin      INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS products (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            description TEXT,
            price       INTEGER NOT NULL,
            image       TEXT,
            category    TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS orders (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id       INTEGER NOT NULL,
            customer_name TEXT NOT NULL,
            phone         TEXT NOT NULL,
            address       TEXT NOT NULL,
            total         INTEGER NOT NULL,
            status        TEXT DEFAULT 'Pending',
            order_date    TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS order_items (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id     INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            quantity     INTEGER NOT NULL,
            price        INTEGER NOT NULL
        );
    """)

    if db.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
        # (name, description, price, picture in static/images, category)
        menu = [
            ("Espresso", "A rich, bold shot of fresh coffee.", 300, "espresso.svg", "Coffee"),
            ("Cappuccino", "Espresso with steamed milk and soft foam.", 450, "cappuccino.svg", "Coffee"),
            ("Cafe Latte", "Smooth espresso with lots of steamed milk.", 480, "latte.svg", "Coffee"),
            ("Mocha", "Chocolate, espresso and creamy milk.", 520, "mocha.svg", "Coffee"),
            ("Caramel Macchiato", "Espresso, milk and sweet caramel.", 550, "caramel_macchiato.svg", "Coffee"),
            ("Iced Coffee", "Chilled coffee and milk over ice.", 430, "iced_coffee.svg", "Cold Drinks"),
            ("Hot Chocolate", "Rich chocolate with marshmallows.", 400, "hot_chocolate.svg", "Hot Drinks"),
            ("Chocolate Muffin", "A soft chocolate chip muffin.", 250, "muffin.svg", "Desserts"),
        ]
        db.executemany(
            "INSERT INTO products (name, description, price, image, category) VALUES (?, ?, ?, ?, ?)",
            menu,
        )
    db.commit()
    db.close()


def get_all_products():
    db = get_db()
    products = db.execute("SELECT * FROM products").fetchall()
    db.close()
    return products


def get_product(product_id):
    """Find one product. Module 3 (Wishlist) also uses this."""
    db = get_db()
    product = db.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    db.close()
    return product


# ---------- Functions that Module 2 (Owner Admin & Order Tracking) uses ----------

def get_orders(user_id=None):
    """Orders with their items: one customer's orders, or every order if no user_id is given."""
    db = get_db()
    if user_id:
        rows = db.execute("SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC", (user_id,)).fetchall()
    else:
        rows = db.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()

    orders = []
    for order in rows:
        items = db.execute("SELECT * FROM order_items WHERE order_id = ?", (order["id"],)).fetchall()
        orders.append({"order": order, "products": items})
    db.close()
    return orders


def update_order_status(order_id, status):
    """Change an order's status."""
    db = get_db()
    db.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
    db.commit()
    db.close()
