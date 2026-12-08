"""
Brew & Bloom - Online Coffee Shop
MAIN FILE (made by the whole group)

This file starts the website and connects the modules.
Each module is in its own folder with its own Python, HTML, CSS and database.
"""
import secrets
from flask import Flask

from module1_shop.routes import shop   # Module 1 - Member 1

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)   # keeps the login session safe

app.register_blueprint(shop)

if __name__ == "__main__":
    app.run()
