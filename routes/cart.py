from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Book, CartItem, SavedItem, Issue
from datetime import datetime, timedelta

cart_bp = Blueprint("cart", __name__, url_prefix="/cart")

@cart_bp.route("/add", methods=["POST"])
@jwt_required()
def add_to_cart():
    user_id = get_jwt_identity()
    data = request.get_json()
    book_id = data.get("book_id")
    quantity = int(data.get("quantity", 1))
    if not book_id:
        return {"msg":"book_id required"}, 400
    book = Book.query.get(book_id)
    if not book:
        return {"msg":"book not found"}, 404
    # if already in cart, update quantity
    existing = CartItem.query.filter_by(user_id=user_id, book_id=book_id).first()
    if existing:
        existing.quantity += quantity
    else:
        ci = CartItem(user_id=user_id, book_id=book_id, quantity=quantity)
        db.session.add(ci)
    db.session.commit()
    return {"msg":"added to cart"}, 200

@cart_bp.route("/checkout", methods=["POST"])
@jwt_required()
def checkout():
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    cart_items = user.cart_items
    if not cart_items:
        return {"msg":"cart empty"}, 400
    issues = []
    total = 0
    for ci in cart_items:
        book = Book.query.get(ci.book_id)
        for _ in range(ci.quantity):
            issue_date = datetime.utcnow()
            return_date = issue_date + timedelta(days=14)
            issue = Issue(user_id=user_id, book_id=book.id, issue_date=issue_date, return_date=return_date, price_at_issue=book.price)
            db.session.add(issue)
            book.issue_count = (book.issue_count or 0) + 1
            total += float(book.price)
            issues.append({
                "book_id": book.id,
                "title": book.title,
                "issue_date": issue_date.isoformat(),
                "return_date": return_date.isoformat(),
                "price": str(book.price)
            })
    # clear cart
    for ci in cart_items:
        db.session.delete(ci)
    db.session.commit()
    bill = {
        "user_id": user_id,
        "items_issued": issues,
        "total_amount": f"{total:.2f}",
        "issue_date": datetime.utcnow().isoformat(),
        "note": "Return date is 14 days from issue"
    }
    return jsonify(bill), 200

@cart_bp.route("/save", methods=["POST"])
@jwt_required()
def save_for_later():
    user_id = get_jwt_identity()
    data = request.get_json()
    book_id = data.get("book_id")
    if not book_id:
        return {"msg":"book_id required"}, 400
    existing = SavedItem.query.filter_by(user_id=user_id, book_id=book_id).first()
    if existing:
        return {"msg":"already saved"}, 200
    si = SavedItem(user_id=user_id, book_id=book_id)
    db.session.add(si)
    db.session.commit()
    return {"msg":"saved"}, 200
