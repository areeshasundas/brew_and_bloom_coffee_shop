"""
Brew & Bloom - Online Coffee Shop
MAIN FILE (made by the whole group)

This file starts the website and connects the 3 modules.
Each module has its own folder with its own Python, HTML, CSS and database:
    module1_customers/  -> Member 1 (home, about, register, login)
    module2_shop/       -> Member 2 (menu, cart, checkout, my orders)
    module3_admin/      -> Member 3 (contact, admin login, admin dashboard)
"""
import secrets
from flask import Flask

from module1_customers.routes import customers   # Module 1 - Member 1

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)   # keeps the login session safe

app.register_blueprint(customers)        # Module 1

if __name__ == "__main__":
    app.run()
