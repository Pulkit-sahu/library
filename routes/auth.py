from flask import Blueprint, request, jsonify
from models import db, User
from utils import hash_password, verify_password
from flask_jwt_extended import create_access_token
from datetime import timedelta

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "customer")
    if not name or not email or not password:
        return jsonify({"msg":"name,email,password required"}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({"msg":"email already registered"}), 400
    u = User(name=name, email=email, password_hash=hash_password(password), role=role)
    db.session.add(u)
    db.session.commit()
    return jsonify({"msg":"user registered", "user_id": u.id}), 201

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        return jsonify({"msg":"email and password required"}), 400
    user = User.query.filter_by(email=email).first()
    if not user or not verify_password(password, user.password_hash):
        return jsonify({"msg":"invalid credentials"}), 401
    additional_claims = {"role": user.role, "name": user.name}
    access_token = create_access_token(identity=str(user.id), additional_claims=additional_claims, expires_delta=timedelta(hours=8))
    return jsonify({"access_token": access_token, "user": {"id": user.id, "name": user.name, "role": user.role}}), 200
