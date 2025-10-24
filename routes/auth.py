from flask import Blueprint, request, jsonify
from models import db, User
from utils import hash_password, verify_password
from flask_jwt_extended import create_access_token
from datetime import timedelta

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


# ==========================================
# ✅ Register User
# ==========================================
@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "customer")

    if not name or not email or not password:
        return jsonify({
            "status": False,
            "message": "name, email, and password are required"
        }), 400

    if User.query.filter_by(email=email).first():
        return jsonify({
            "status": False,
            "message": "Email already registered"
        }), 400

    u = User(
        name=name,
        email=email,
        password_hash=hash_password(password),
        role=role
    )

    db.session.add(u)
    db.session.commit()

    return jsonify({
        "status": True,
        "message": "User registered successfully",
        "data": {
            "user_id": u.id,
            "name": u.name,
            "email": u.email,
            "role": u.role
        }
    }), 201


# ==========================================
# ✅ Login User
# ==========================================
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({
            "status": False,
            "message": "email and password are required"
        }), 400

    user = User.query.filter_by(email=email).first()

    if not user or not verify_password(password, user.password_hash):
        return jsonify({
            "status": False,
            "message": "Invalid email or password"
        }), 401

    additional_claims = {
        "role": user.role,
        "name": user.name
    }
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims=additional_claims,
        expires_delta=timedelta(hours=8)
    )

    return jsonify({
        "status": True,
        "message": "Login successful",
        "data": {
            "access_token": access_token,
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role
            }
        }
    }), 200
