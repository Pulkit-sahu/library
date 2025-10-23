from flask import Flask, jsonify
from config import Config
from models import db
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from routes.auth import auth_bp
from routes.books import books_bp
from routes.cart import cart_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    migrate = Migrate(app, db)
    jwt = JWTManager(app)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(books_bp)
    app.register_blueprint(cart_bp)

    # Simple routes
    @app.route("/")
    def index():
        return jsonify({"msg": "Library Management API", "status": "ok"})

    @app.route("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    # ✅ Create tables once at startup (Flask 3.x compatible)
    tables_created = {"done": False}

    @app.before_request
    def initialize_database_once():
        if not tables_created["done"]:
            with app.app_context():
                db.create_all()
                tables_created["done"] = True
                print("✅ Database tables verified/created successfully.")

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
