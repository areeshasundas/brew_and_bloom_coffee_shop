# Brew & Bloom – Online Coffee Shop

A first-semester ICT group project made with **Python (Flask)**, **HTML**, **CSS** and **SQLite**.
Customers can sign up, browse the coffee menu, add drinks to a cart and order with **Cash on Delivery**.
The shop owner manages the orders from an admin dashboard.

## The 3 modules

The website is divided into **3 modules**. Each member made one module: its own pages (HTML + CSS),
its own backend (Python) and its own database. Every module folder has the same parts:

```
moduleX_name/
├── routes.py      backend: the pages and what they do
├── database.py    database: creates and opens this module's own database file
├── templates/     frontend: the HTML pages
└── static/        frontend: the CSS file
```

| Module | Folder | Member | Pages | Database |
|---|---|---|---|---|
| 1. Customers | `module1_customers/` | Member 1 | Home, About, Register, Login, Logout | `customers.db` – users |
| 2. Menu & Orders | `module2_shop/` | Member 2 | Menu, Cart, Checkout, Order Success, My Orders | `shop.db` – products, orders, order_items |
| 3. Admin & Contact | `module3_admin/` | Member 3 | Contact, Admin Login, Admin Dashboard | `admin.db` – admins, messages |

Made together by the group: `app.py`, `templates/base.html` (top menu and footer),
`static/style.css` (colours, buttons and forms) and `create_admin.py`.

## How the modules are connected
1. `app.py` joins the modules with `app.register_blueprint(...)`.
2. **Module 1 → Module 2:** when a customer logs in, Module 1 saves `user_id` and `user_name`
   in the session. Module 2 uses them to know who is placing an order.
3. **Module 2 → Module 3:** the admin dashboard uses Module 2's `get_all_orders()` and
   `update_order_status()` functions to show orders and change their status.
4. `templates/base.html` has the top menu with links to every module's pages.

## How to run
1. Open this folder in VS Code and open the terminal.
2. `py -m venv venv` and then `venv\Scripts\activate`
3. `py -m pip install -r requirements.txt`
4. Create the owner's admin account (only once): `py create_admin.py`
5. Start the website: `py app.py`
6. Open `http://127.0.0.1:5000`. The owner logs in at `http://127.0.0.1:5000/admin/login`.

The database files are created automatically the first time the website starts.

## Changing the colours
All colours are at the top of `static/style.css`. Change them there and the whole website changes.

## Notes
- Cash on Delivery is a demonstration payment method.
- This is a classroom project, not a real online store.
