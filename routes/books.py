from flask import Blueprint, request, jsonify
from models import db, Book, Issue
from utils import role_required
from flask_jwt_extended import jwt_required

books_bp = Blueprint("books", __name__, url_prefix="/books")


# ==========================================
# ✅ Add Book (Librarian Only)
# ==========================================
@books_bp.route("", methods=["POST"])
@jwt_required()
@role_required("librarian")
def add_book():
    data = request.get_json()
    title = data.get("title")
    author = data.get("author")
    isbn = data.get("isbn")
    price = data.get("price", 0.00)
    cover = data.get("cover_image_url")
    rent_days = data.get("rent_days", 1)  # Default 7 days rental period

    if not title or not author:
        return jsonify({
            "status": False,
            "message": "title and author required"
        }), 400

    b = Book(
        title=title,
        author=author,
        isbn=isbn,
        price=price,
        cover_image_url=cover,
        rent_days=rent_days
    )
    db.session.add(b)
    db.session.commit()

    return jsonify({
        "status": True,
        "message": "Book added successfully",
        "data": {
            "book_id": b.id,
            "title": b.title,
            "author": b.author,
            "rent_days": rent_days
        }
    }), 201


# ==========================================
# ✅ Delete Book (Librarian Only)
# ==========================================
@books_bp.route("/<int:book_id>", methods=["DELETE"])
@jwt_required()
@role_required("librarian")
def delete_book(book_id):
    book = Book.query.get(book_id)
    if not book:
        return jsonify({
            "status": False,
            "message": "Book not found"
        }), 404

    db.session.delete(book)
    db.session.commit()

    return jsonify({
        "status": True,
        "message": "Book deleted successfully",
        "data": {"book_id": book_id}
    }), 200


# ==========================================
# ✅ List All Books (Customers or Librarian)
# ==========================================
@books_bp.route("", methods=["GET"])
def list_books():
    sort = request.args.get("sort")  # "most_issued", "least_issued", "author"
    q = Book.query

    if sort == "most_issued":
        q = q.order_by(Book.issue_count.desc())
    elif sort == "least_issued":
        q = q.order_by(Book.issue_count.asc())
    elif sort == "author":
        q = q.order_by(Book.author.asc())

    books = q.all()

    books_json = [{
        "id": b.id,
        "title": b.title,
        "author": b.author,
        "isbn": b.isbn,
        "price": str(b.price),
        "cover_image_url": b.cover_image_url,
        "issue_count": b.issue_count,
        "rent_days": getattr(b, "rent_days", 7)
    } for b in books]

    return jsonify({
        "status": True,
        "message": "Books fetched successfully",
        "data": books_json
    }), 200


# ==========================================
# ✅ Book Report (Librarian Only)
# ==========================================
@books_bp.route("/report", methods=["GET"])
@jwt_required()
@role_required("librarian")
def book_report():
    sort = request.args.get("sort")  # "most_issued", "least_issued", "author"
    q = Book.query

    if sort == "most_issued":
        q = q.order_by(Book.issue_count.desc())
    elif sort == "least_issued":
        q = q.order_by(Book.issue_count.asc())
    elif sort == "author":
        q = q.order_by(Book.author.asc())

    books = q.all()
    report = [{
        "book_id": b.id,
        "title": b.title,
        "author": b.author,
        "issued_count": b.issue_count,
        "rent_days": getattr(b, "rent_days", 7)
    } for b in books]

    return jsonify({
        "status": True,
        "message": "Book report generated successfully",
        "data": report
    }), 200
