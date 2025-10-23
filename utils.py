from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt
from flask import jsonify

def hash_password(password: str):
    return generate_password_hash(password)

def verify_password(password: str, password_hash: str):
    return check_password_hash(password_hash, password)

def role_required(required_roles):
    if isinstance(required_roles, str):
        required_roles = [required_roles]
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            role = claims.get("role")
            # print("roles", role, required_roles)
            if role not in required_roles:
                return jsonify({"msg": "Forbidden: insufficient role"}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator
