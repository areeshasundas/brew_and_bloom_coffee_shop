from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from pathlib import Path
import os
import secrets
from database import init_db, get_db

app = Flask(__name__)
PROJECT_DIR = Path(__file__).resolve().parent
SECRET_KEY_FILE = PROJECT_DIR / ".flask_secret_key"


def get_secret_key():
    """Load a stable secret key, creating a strong random one for local use."""
    configured_key = os.environ.get("BREW_BLOOM_SECRET_KEY")
    if configured_key:
        return configured_key

    if SECRET_KEY_FILE.exists():
        return SECRET_KEY_FILE.read_text(encoding="utf-8").strip()

    new_key = secrets.token_hex(32)
    SECRET_KEY_FILE.write_text(new_key, encoding="utf-8")
    return new_key


app = Flask(__name__)
app.config["SECRET_KEY"] = get_secret_key()
app.config["DATABASE"] = str(PROJECT_DIR / "coffee_shop.db")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False  # Local classroom server uses HTTP. Enable HTTPS before deployment.

# Create the database and sample products the first time the app runs.
init_db(app.config["DATABASE"])


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped_view


def admin_required(view):
    """Allow access only to a logged-in account explicitly marked as admin."""
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get("user_id") or not session.get("is_admin"):
            flash("Please log in with the owner admin account.", "warning")
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)
    return wrapped_view


def cart_details():
    """Return cart rows and the calculated total using current database prices."""
    cart = session.get("cart", {})
    items = []
    total = 0.0
    if not cart:
        return items, total

    db = get_db(app.config["DATABASE"])
    for product_id, quantity in cart.items():
        product = db.execute(
            "SELECT * FROM products WHERE product_id = ? AND availability = 1",
            (int(product_id),)
        ).fetchone()
        if product:
            subtotal = float(product["price"]) * int(quantity)
            items.append({"product": product, "quantity": int(quantity), "subtotal": subtotal})
            total += subtotal
    db.close()
    return items, total


@app.context_processor
def inject_cart_count():
    return {"cart_count": sum(int(q) for q in session.get("cart", {}).values())}


@app.route("/")
def home():
    db = get_db(app.config["DATABASE"])
    featured = db.execute(
        "SELECT * FROM products WHERE availability = 1 ORDER BY product_id LIMIT 3"
    ).fetchall()
    db.close()
    return render_template("index.html", featured=featured)


@app.route("/menu")
def menu():
    db = get_db(app.config["DATABASE"])
    products = db.execute(
        "SELECT * FROM products WHERE availability = 1 ORDER BY category, product_name"
    ).fetchall()
    db.close()
    return render_template("menu.html", products=products)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Name, email and password are required.", "danger")
            return render_template("register.html")
        if len(password) < 6:
            flash("Password must contain at least 6 characters.", "danger")
            return render_template("register.html")

        db = get_db(app.config["DATABASE"])
        try:
            cursor = db.execute(
                """INSERT INTO users (name, email, phone, password_hash)
                   VALUES (?, ?, ?, ?)""",
                (name, email, phone, generate_password_hash(password))
            )
            db.commit()
            session.clear()
            session["user_id"] = cursor.lastrowid
            session["user_name"] = name
            session["is_admin"] = False
            flash("Your account has been created. Welcome!", "success")
            return redirect(url_for("menu"))
        except Exception:
            db.rollback()
            flash("That email may already be registered. Please try another.", "danger")
        finally:
            db.close()
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        db = get_db(app.config["DATABASE"])
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        db.close()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["user_id"]
            session["user_name"] = user["name"]
            session["is_admin"] = bool(user["is_admin"])
            flash(f"Welcome back, {user['name']}!", "success")
            if user["is_admin"]:
                return redirect(url_for("admin_dashboard"))
            return redirect(url_for("menu"))
        flash("Incorrect email or password.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("home"))


@app.route("/cart")
def cart():
    items, total = cart_details()
    return render_template("cart.html", items=items, total=total)


@app.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    db = get_db(app.config["DATABASE"])
    product = db.execute(
        "SELECT product_id FROM products WHERE product_id = ? AND availability = 1",
        (product_id,)
    ).fetchone()
    db.close()
    if not product:
        flash("That product is currently unavailable.", "danger")
        return redirect(url_for("menu"))

    cart_data = session.get("cart", {})
    key = str(product_id)
    cart_data[key] = min(int(cart_data.get(key, 0)) + 1, 20)
    session["cart"] = cart_data
    flash("Added to your cart.", "success")
    return redirect(request.referrer or url_for("menu"))


@app.route("/cart/update/<int:product_id>", methods=["POST"])
def update_cart(product_id):
    quantity = request.form.get("quantity", "1")
    try:
        quantity = int(quantity)
    except ValueError:
        quantity = 1

    cart_data = session.get("cart", {})
    key = str(product_id)
    if quantity <= 0:
        cart_data.pop(key, None)
    elif key in cart_data:
        cart_data[key] = min(quantity, 20)
    session["cart"] = cart_data
    flash("Cart updated.", "success")
    return redirect(url_for("cart"))


@app.route("/cart/remove/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    cart_data = session.get("cart", {})
    cart_data.pop(str(product_id), None)
    session["cart"] = cart_data
    flash("Item removed from your cart.", "success")
    return redirect(url_for("cart"))


@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    items, total = cart_details()
    if not items:
        flash("Your cart is empty. Add something delicious first!", "warning")
        return redirect(url_for("menu"))

    if request.method == "POST":
        customer_name = request.form.get("customer_name", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()

        if not customer_name or not phone or not address:
            flash("Please complete all checkout fields.", "danger")
            return render_template("checkout.html", items=items, total=total)

        db = get_db(app.config["DATABASE"])
        try:
            cursor = db.execute(
                """INSERT INTO orders (user_id, total_amount, address, phone, status)
                   VALUES (?, ?, ?, ?, ?)""",
                (session["user_id"], total, address, phone, "Pending")
            )
            order_id = cursor.lastrowid

            for item in items:
                db.execute(
                    """INSERT INTO order_items
                       (order_id, product_id, quantity, unit_price)
                       VALUES (?, ?, ?, ?)""",
                    (order_id, item["product"]["product_id"],
                     item["quantity"], item["product"]["price"])
                )
            db.commit()
            session["cart"] = {}
            return redirect(url_for("order_success", order_id=order_id))
        except Exception:
            db.rollback()
            flash("We could not save your order. Please try again.", "danger")
        finally:
            db.close()

    return render_template("checkout.html", items=items, total=total)


@app.route("/order-success/<int:order_id>")
@login_required
def order_success(order_id):
    db = get_db(app.config["DATABASE"])
    order = db.execute(
        "SELECT * FROM orders WHERE order_id = ? AND user_id = ?",
        (order_id, session["user_id"])
    ).fetchone()
    db.close()
    if not order:
        flash("Order not found.", "danger")
        return redirect(url_for("orders"))
    return render_template("order_success.html", order=order)


@app.route("/orders")
@login_required
def orders():
    db = get_db(app.config["DATABASE"])
    order_rows = db.execute(
        "SELECT * FROM orders WHERE user_id = ? ORDER BY order_date DESC",
        (session["user_id"],)
    ).fetchall()
    db.close()
    return render_template("orders.html", orders=order_rows)


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("user_id") and session.get("is_admin"):
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        db = get_db(app.config["DATABASE"])
        admin = db.execute(
            "SELECT * FROM users WHERE email = ? AND is_admin = 1", (email,)
        ).fetchone()
        db.close()

        if admin and check_password_hash(admin["password_hash"], password):
            session.clear()
            session["user_id"] = admin["user_id"]
            session["user_name"] = admin["name"]
            session["is_admin"] = True
            flash("Welcome to the owner dashboard.", "success")
            return redirect(url_for("admin_dashboard"))
        flash("Admin email or password is incorrect.", "danger")

    return render_template("admin_login.html")


@app.route("/admin")
@admin_required
def admin_dashboard():
    db = get_db(app.config["DATABASE"])
    orders = db.execute(
        """SELECT orders.*, users.name AS customer_name, users.email AS customer_email
           FROM orders JOIN users ON users.user_id = orders.user_id
           ORDER BY orders.order_date DESC, orders.order_id DESC"""
    ).fetchall()
    item_rows = db.execute(
        """SELECT order_items.order_id, order_items.quantity, order_items.unit_price,
                  products.product_name
           FROM order_items JOIN products ON products.product_id = order_items.product_id
           ORDER BY order_items.item_id"""
    ).fetchall()
    stats = db.execute(
        """SELECT COUNT(*) AS total_orders,
                  COALESCE(SUM(total_amount), 0) AS total_sales,
                  COUNT(DISTINCT user_id) AS customers
           FROM orders"""
    ).fetchone()
    messages = db.execute(
        "SELECT * FROM messages ORDER BY sent_at DESC, message_id DESC"
    ).fetchall()
    db.close()

    items_by_order = {}
    for item in item_rows:
        items_by_order.setdefault(item["order_id"], []).append(item)

    return render_template(
        "admin_dashboard.html", orders=orders, items_by_order=items_by_order,
        stats=stats, messages=messages
    )


@app.route("/admin/order/<int:order_id>/status", methods=["POST"])
@admin_required
def admin_update_order_status(order_id):
    allowed_statuses = {"Pending", "Confirmed", "Preparing", "Ready", "Completed", "Cancelled"}
    new_status = request.form.get("status", "")
    if new_status not in allowed_statuses:
        flash("Please choose a valid order status.", "danger")
        return redirect(url_for("admin_dashboard"))

    db = get_db(app.config["DATABASE"])
    cursor = db.execute(
        "UPDATE orders SET status = ? WHERE order_id = ?", (new_status, order_id)
    )
    db.commit()
    db.close()
    if cursor.rowcount:
        flash(f"Order #{order_id} status updated to {new_status}.", "success")
    else:
        flash("Order not found.", "danger")
    return redirect(url_for("admin_dashboard"))


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()
        if not name or not email or not message:
            flash("Please fill in every field.", "danger")
        else:
            db = get_db(app.config["DATABASE"])
            db.execute(
                "INSERT INTO messages (name, email, message) VALUES (?, ?, ?)",
                (name, email, message)
            )
            db.commit()
            db.close()
            flash("Thank you! Your message has been received.", "success")
            return redirect(url_for("contact"))
    return render_template("contact.html")


if __name__ == "__main__":
    app.run(debug=False)
