# Brew & Bloom – Online Coffee Shop

A student ICT project built with HTML, CSS, Python Flask and SQLite.

## Features
- Customer registration and login
- Coffee menu loaded from SQLite
- Shopping cart with quantity updates
- Checkout and Cash on Delivery
- Order confirmation and customer order history
- Separate owner admin login and dashboard to view all customer orders
- Admin order status management and sales/order summary
- Admin dashboard section to read all customer contact messages (name, email, message and date)
- Contact form
- Password hashing and parameterized SQL queries
- Admin-only dashboard protected by an admin account flag

## Requirements
- Python 3.10 or newer
- Visual Studio Code (recommended)

## Run the project
1. Extract the ZIP file.
2. Open the `brew_and_bloom_coffee_shop` folder in VS Code.
3. Open the terminal in VS Code.
4. Create a virtual environment (recommended):
   - Windows: `py -m venv venv`
   - Activate: `venv\Scripts\activate`
5. Install packages:
   - `py -m pip install -r requirements.txt`
6. Start the website:
   - `py app.py`
7. Open `http://127.0.0.1:5000` in your browser.
8. Register a customer account and test the website.

## Set up the coffee shop owner account
1. Open a second VS Code terminal in the project folder.
2. Run `py create_admin.py` (Windows) or `python create_admin.py`.
3. Enter the owner's name, email, and a password of at least 8 characters.
4. Start the website with `py app.py`.
5. Open `http://127.0.0.1:5000/admin/login` and sign in using the owner details.
6. The owner dashboard shows every customer's orders, lets the owner update order status, and displays messages submitted through the Contact page under **Contact Messages**.

Only an account created/promoted by `create_admin.py` can access the admin dashboard. Normal customer registrations are not admins. Admin passwords are stored as secure password hashes, not plain text. The database initializer safely adds the admin permission column to an older existing database without deleting existing customers or orders.

The app creates a strong random Flask session secret in `.flask_secret_key` the first time it runs. Keep this file private and do not share it publicly. Debug mode is disabled by default. This is still a classroom project; add CSRF protection, HTTPS, and login rate limiting before any public deployment.

The SQLite database `coffee_shop.db` is automatically created the first time the app starts.
Sample menu products are inserted automatically.

## Team responsibilities
- Member 1 (Frontend): `templates/` and `static/css/style.css`
- Member 2 (Backend): `app.py` and integration/testing
- Member 3 (Database): `database.py`, database tables and sample product data

## Important notes
- The app uses Cash on Delivery as a demonstration payment method.
- This is a classroom/demo project, not a production-ready store.
- Before public deployment, configure `BREW_BLOOM_SECRET_KEY`, use HTTPS, add CSRF protection and login rate limiting, and review security settings.
