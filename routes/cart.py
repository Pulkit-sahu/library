from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Book, CartItem, SavedItem, Issue
from datetime import datetime, timedelta

cart_bp = Blueprint("cart", __name__, url_prefix="/cart")


# ==========================================
# ✅ Add to Cart
# ==========================================
@cart_bp.route("/add", methods=["POST"])
@jwt_required()
def add_to_cart():
    user_id = get_jwt_identity()
    data = request.get_json()
    book_id = data.get("book_id")
    quantity = int(data.get("quantity", 1))

    if not book_id:
        return jsonify({"status": False, "message": "book_id required"}), 400

    book = Book.query.get(book_id)
    if not book:
        return jsonify({"status": False, "message": "book not found"}), 404

    existing = CartItem.query.filter_by(user_id=user_id, book_id=book_id).first()
    if existing:
        existing.quantity += quantity
    else:
        ci = CartItem(user_id=user_id, book_id=book_id, quantity=quantity)
        db.session.add(ci)
    db.session.commit()

    return jsonify({
        "status": True,
        "message": "Book added to cart successfully",
        "data": {"book_id": book_id, "quantity": quantity}
    }), 200


# ==========================================
# ✅ Checkout (Issue Books)
# ==========================================
@cart_bp.route("/checkout", methods=["POST"])
@jwt_required()
def checkout():
    user_id = get_jwt_identity()
    data = request.get_json()
    book_ids = data.get("book_ids", [])

    if not book_ids:
        return jsonify({"status": False, "message": "No books provided"}), 400

    issued_books = []
    for book_id in book_ids:
        book = Book.query.get(book_id)
        if not book:
            continue

        issue_date = datetime.utcnow()
        return_date = issue_date + timedelta(days=book.rent_days)

        issue = Issue(
            user_id=user_id,
            book_id=book.id,
            issue_date=issue_date,
            return_date=return_date,
            returned=False
        )
        db.session.add(issue)
        book.issue_count += 1

        issued_books.append({
            "book_title": book.title,
            "rent_price": float(book.price),
            "return_date": return_date.isoformat()
        })

    db.session.commit()

    return jsonify({
        "status": True,
        "message": "Books issued successfully",
        "data": {"issued_books": issued_books}
    }), 201


# ==========================================
# ✅ Return Book with Fine Calculation
# ==========================================
@cart_bp.route("/return", methods=["POST"])
@jwt_required()
def return_book():
    user_id = get_jwt_identity()
    data = request.get_json()
    book_id = data.get("book_id")

    if not book_id:
        return jsonify({"status": False, "message": "book_id required"}), 400

    issue = Issue.query.filter_by(book_id=book_id, user_id=user_id, returned=False).first()
    if not issue:
        return jsonify({"status": False, "message": "No active issue found"}), 404

    book = Book.query.get(issue.book_id)
    today = datetime.utcnow()
    fine = 0
    days_late = 0

    if today > issue.return_date:
        days_late = (today - issue.return_date).days
        fine = days_late * 10  # ₹10 per day late

    total_fee = float(book.price) + fine

    issue.returned = True
    db.session.commit()

    return jsonify({
        "status": True,
        "message": "Book returned successfully",
        "data": {
            "book_title": book.title,
            "rent_price": float(book.price),
            "fine": fine,
            "total_fee": total_fee,
            "days_late": days_late,
            "actual_return_date": today.isoformat()
        }
    }), 200


# ==========================================
# ✅ Save for Later
# ==========================================
@cart_bp.route("/save", methods=["POST"])
@jwt_required()
def save_for_later():
    user_id = get_jwt_identity()
    data = request.get_json()
    book_id = data.get("book_id")

    if not book_id:
        return jsonify({"status": False, "message": "book_id required"}), 400

    existing = SavedItem.query.filter_by(user_id=user_id, book_id=book_id).first()
    if existing:
        return jsonify({"status": True, "message": "Book already saved"}), 200

    si = SavedItem(user_id=user_id, book_id=book_id)
    db.session.add(si)
    db.session.commit()

    return jsonify({
        "status": True,
        "message": "Book saved for later successfully",
        "data": {"book_id": book_id}
    }), 200


# ==========================================
# ✅ Get Issues (User-wise or Self)
# ==========================================
@cart_bp.route("/issues", methods=["GET"])
@jwt_required()
def get_issues():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    active_only = request.args.get("active")

    if not user:
        return jsonify({"status": False, "message": "User not found"}), 404

    query = Issue.query
    if user.role != "librarian":
        query = query.filter_by(user_id=user_id)
    if active_only and active_only.lower() == "true":
        query = query.filter_by(returned=False)

    issues = query.order_by(Issue.issue_date.desc()).all()
    results = {}

    for i in issues:
        book = Book.query.get(i.book_id)
        borrower = User.query.get(i.user_id)

        entry = {
            "issue_id": i.id,
            "book_title": book.title if book else None,
            "returned": i.returned,
            "issue_date": i.issue_date.isoformat(),
            "return_date": i.return_date.isoformat() if i.return_date else None
        }

        if user.role == "librarian":
            uname = borrower.name
            results.setdefault(uname, []).append(entry)
        else:
            results.setdefault("my_issues", []).append(entry)

    return jsonify({
        "status": True,
        "message": "Issues fetched successfully",
        "data": results
    }), 200
