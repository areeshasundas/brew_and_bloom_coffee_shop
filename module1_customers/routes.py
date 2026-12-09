"""
MODULE 1 : CUSTOMERS
Made by  : Member 1 (write your name here)
Pages    : Home, About, Register, Login, Logout
Database : module1_customers/customers.db  (table: users)
Link     : when a customer logs in, this module saves user_id and user_name
           in the session. Module 2 uses them to know who is ordering.
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

from .database import get_db, init_db

customers = Blueprint(
    "customers", __name__,
    template_folder="templates",
    static_folder="static",
    static_url_path="/customers/static",
)

init_db()


@customers.route("/")
def home():
    return render_template("customers/index.html")


@customers.route("/about")
def about():
    return render_template("customers/about.html")


@customers.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")

        if not name or not email or len(password) < 6:
            flash("Please fill in your name and email. The password needs at least 6 characters.", "danger")
            return render_template("customers/register.html")

        db = get_db()
        if db.execute("SELECT user_id FROM users WHERE email = ?", (email,)).fetchone():
            db.close()
            flash("That email is already registered. Please log in.", "danger")
            return render_template("customers/register.html")

        cursor = db.execute(
            "INSERT INTO users (name, email, phone, password_hash) VALUES (?, ?, ?, ?)",
            (name, email, phone, generate_password_hash(password)),
        )
        db.commit()
        db.close()

        # Log the new customer in straight away
        session["user_id"] = cursor.lastrowid
        session["user_name"] = name
        flash("Your account has been created. Welcome!", "success")
        return redirect("/menu")

    return render_template("customers/register.html")


@customers.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        db = get_db()
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        db.close()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["user_id"]
            session["user_name"] = user["name"]
            flash(f"Welcome back, {user['name']}!", "success")
            return redirect("/menu")

        flash("Incorrect email or password.", "danger")

    return render_template("customers/login.html")


@customers.route("/logout")
def logout():
    session.pop("user_id", None)
    session.pop("user_name", None)
    session.pop("cart", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("customers.home"))
