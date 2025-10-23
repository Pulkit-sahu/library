from flask import Blueprint
from .auth import auth_bp
from .books import books_bp
from .cart import cart_bp

api_bp = Blueprint("api", __name__)
# Blueprints will be registered in app.py
