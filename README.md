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

## Team modules
The project has 3 modules. Each member made one module with its own Python, HTML, CSS and database.

| Module | Member | Files | Database |
|---|---|---|---|
| 1. Online Coffee Shop | Member 1 | `app.py`, `database.py`, `create_admin.py`, `templates/`, `static/css/style.css` | `coffee_shop.db` |
| 2. AI Chatbot (Brew Bot) | Member 2 | `module2_chatbot/` | `module2_chatbot/chatbot.db` |
| 3. Reviews & Wishlist | Member 3 | `module3_favourites/` | `module3_favourites/favourites.db` |

### Module 1 – Online Coffee Shop (Member 1)
Customer registration and login, the coffee menu, shopping cart, checkout with Cash on Delivery,
order history, contact form, and the owner's admin dashboard.

### Module 2 – AI Chatbot (Member 2)
- A chat page where customers ask questions and Brew Bot answers.
- It reads the real menu, so it knows every drink and price.
- It recommends drinks (sweet, cold, strong, cheapest...).
- It tells logged-in customers the status of their last order.
- It answers questions about payment, delivery and opening hours.
- Quick-question buttons, a Clear chat button, and a chat button on every page.
- It is a rule-based chatbot: it finds key words in the question and picks the right answer.

### Module 3 – Reviews & Wishlist (Member 3)
- Customers rate the shop 1 to 5 stars and write a comment; everyone sees the average rating.
- A heart button on every menu item saves the drink to the customer's wishlist.
- The My Wishlist page shows saved drinks with an Add to cart button.

### How the modules are connected
- Modules 2 and 3 are Flask Blueprints. `app.py` connects them with `app.register_blueprint(...)`.
- Both know who is logged in from the session that Module 1's login page creates.
- Both read drinks (and the chatbot reads orders) from Module 1's `coffee_shop.db`.
- `templates/base.html` loads each module's CSS file and shows their links in the top menu.

## Important notes
- The app uses Cash on Delivery as a demonstration payment method.
- This is a classroom/demo project, not a production-ready store.
- Before public deployment, configure `BREW_BLOOM_SECRET_KEY`, use HTTPS, add CSRF protection and login rate limiting, and review security settings.
