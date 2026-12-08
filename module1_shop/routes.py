"""
MODULE 1 : SHOP & ORDERS
Made by  : Member 1 (write your name here)
Features : - home page and coffee menu with pictures
           - customer sign up, log in and log out
           - shopping cart and checkout (Cash on Delivery)
           - My Orders page
Database : module1_shop/shop.db
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

from .database import get_db, init_db, get_all_products, get_product

shop = Blueprint(
    "shop", __name__,
    template_folder="templates",
    static_folder="static",
    static_url_path="/shop/static",
)

init_db()


@shop.app_context_processor
def add_cart_count():
    """Shows the number of items in the cart on every page."""
    return {"cart_count": sum(session.get("cart", {}).values())}


# ------------------------- Pages -------------------------

@shop.route("/")
def home():
    return render_template("shop/home.html", favourites=get_all_products()[:3])


@shop.route("/menu")
def menu():
    return render_template("shop/menu.html", products=get_all_products())


# ------------------------- Accounts -------------------------

@shop.route("/account")
def account():
    return render_template("shop/account.html")


@shop.route("/register", methods=["POST"])
def register():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not name or not email or len(password) < 6:
        flash("Please fill in every box. The password needs at least 6 characters.")
        return redirect(url_for("shop.account"))

    db = get_db()
    if db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone():
        db.close()
        flash("This email already has an account. Please log in.")
        return redirect(url_for("shop.account"))

    db.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        (name, email, generate_password_hash(password)),
    )
    db.commit()
    db.close()
    flash("Account created! You can log in now.")
    return redirect(url_for("shop.account"))


@shop.route("/login", methods=["POST"])
def login():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    db = get_db()
    user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    db.close()

    if user and check_password_hash(user["password_hash"], password):
        # Modules 2 and 3 also read these to know who is logged in
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        session["is_admin"] = user["is_admin"] == 1
        flash(f"Welcome, {user['name']}!")
        return redirect(url_for("shop.menu"))

    flash("Wrong email or password.")
    return redirect(url_for("shop.account"))


@shop.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("shop.home"))


# ------------------------- Cart -------------------------
# The cart is kept in the session like this: {"product id": quantity}

def get_cart():
    """Return the items in the cart and the total price."""
    items = []
    total = 0
    for product_id, quantity in session.get("cart", {}).items():
        product = get_product(product_id)
        if product:
            subtotal = product["price"] * quantity
            items.append({"product": product, "quantity": quantity, "subtotal": subtotal})
            total += subtotal
    return items, total


@shop.route("/cart")
def cart():
    items, total = get_cart()
    return render_template("shop/cart.html", items=items, total=total)


@shop.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    cart_data = session.get("cart", {})
    key = str(product_id)
    cart_data[key] = min(cart_data.get(key, 0) + 1, 20)   # at most 20 of one item
    session["cart"] = cart_data
    flash("Added to your cart.")
    return redirect(request.referrer or url_for("shop.menu"))


@shop.route("/cart/remove/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    cart_data = session.get("cart", {})
    cart_data.pop(str(product_id), None)
    session["cart"] = cart_data
    return redirect(url_for("shop.cart"))


# ------------------------- Orders -------------------------

@shop.route("/checkout", methods=["POST"])
def checkout():
    if "user_id" not in session:
        flash("Please log in to place your order.")
        return redirect(url_for("shop.account"))

    items, total = get_cart()
    phone = request.form.get("phone", "").strip()
    address = request.form.get("address", "").strip()

    if not items:
        flash("Your cart is empty.")
        return redirect(url_for("shop.menu"))
    if not phone or not address:
        flash("Please enter your phone number and address.")
        return redirect(url_for("shop.cart"))

    db = get_db()
    cursor = db.execute(
        "INSERT INTO orders (user_id, customer_name, phone, address, total) VALUES (?, ?, ?, ?, ?)",
        (session["user_id"], session["user_name"], phone, address, total),
    )
    order_id = cursor.lastrowid
    for item in items:
        db.execute(
            "INSERT INTO order_items (order_id, product_name, quantity, price) VALUES (?, ?, ?, ?)",
            (order_id, item["product"]["name"], item["quantity"], item["product"]["price"]),
        )
    db.commit()
    db.close()

    session["cart"] = {}
    flash(f"Thank you! Order #{order_id} is placed. Please pay cash on delivery.")
    return redirect(url_for("shop.my_orders"))


@shop.route("/my-orders")
def my_orders():
    if "user_id" not in session:
        return redirect(url_for("shop.account"))

    db = get_db()
    orders = db.execute(
        "SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC", (session["user_id"],)
    ).fetchall()
    db.close()
    return render_template("shop/my_orders.html", orders=orders)
