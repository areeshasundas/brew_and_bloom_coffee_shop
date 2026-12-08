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
| 1. Shop & Orders | `module1_shop/` | Member 1 | Home page, menu with pictures, login / sign up, cart, checkout (Cash on Delivery), My Orders | `shop.db` |
| 2. Reviews & Contact | `module2_reviews/` | Member 2 | Star ratings and reviews with the average rating, Contact page, owner's Messages page | `reviews.db` |
| 3. Wishlist & Owner Dashboard | `module3_wishlist/` | Member 3 | Heart button to save drinks, My Wishlist page, owner dashboard with sales summary, most-loved drinks and order status | `wishlist.db` |

Made together by the group: `app.py`, `templates/base.html`, `static/style.css`, `create_admin.py`.

## How the modules are connected
1. `app.py` joins the modules with `app.register_blueprint(...)`.
2. Module 1's login saves `user_id`, `user_name` and `is_admin` in the **session**.
   Modules 2 and 3 read the session to know who is logged in.
3. Module 3 uses Module 1's functions `get_product()`, `get_all_orders()` and
   `update_order_status()` to show drinks and orders.
4. `templates/base.html` loads every module's CSS file and shows their links in the top menu.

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
