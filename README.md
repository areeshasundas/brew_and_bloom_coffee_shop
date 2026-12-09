# Brew & Bloom – Online Coffee Shop

A first-semester ICT group project made with **Python (Flask)**, **HTML**, **CSS** and **SQLite**.
Customers order coffee online and pay **Cash on Delivery**.

The website has **3 modules**, one for each group member.
Every module is a folder with the same parts:

```
moduleX_name/
├── routes.py      Python: the pages and what they do
├── database.py    Python: this module's own database
├── templates/     HTML pages
└── static/        CSS file (Module 1 also has the menu pictures)
```

## Who made what

| Module | Folder | Member | Features | Database |
|---|---|---|---|---|
| 1. Shop | `module1_shop/` | Member 1 | Home page, menu with pictures, login / sign up, cart and checkout (Cash on Delivery) | `shop.db` |
| 2. Owner Admin & Order Tracking | `module2_admin/` | Member 2 | Owner dashboard (sales summary, best sellers, change order status), customers track orders on a progress bar, Contact page and owner's Messages page | `admin.db` |
| 3. Reviews & Wishlist | `module3_favourites/` | Member 3 | Star ratings and reviews with the average rating, heart button to save drinks, My Wishlist page | `favourites.db` |

Made together by the group: `app.py`, `templates/base.html`, `static/style.css`, `create_admin.py`.

## How the modules are connected
1. `app.py` joins the modules with `app.register_blueprint(...)`.
2. Module 1's login saves `user_id`, `user_name` and `is_admin` in the **session**.
   Modules 2 and 3 read the session to know who is logged in.
3. Module 2 uses Module 1's `get_orders()` and `update_order_status()` to show and change orders.
4. Module 3 uses Module 1's `get_product()` to show the saved drinks.
5. `templates/base.html` loads every module's CSS file and shows their links in the top menu.

## How to run
1. Open this folder in VS Code and open the terminal.
2. `py -m venv venv` and then `venv\Scripts\activate`
3. `py -m pip install -r requirements.txt`
4. Make the owner account (only once): `py create_admin.py`
5. Start the website: `py app.py`
6. Open `http://127.0.0.1:5000`

The databases are created automatically the first time the website starts.
The owner logs in on the normal Login page and then sees **Dashboard** and **Messages** in the top menu.

## Changing the colours
All colours are at the top of `static/style.css`. Change them there and the whole website changes.
