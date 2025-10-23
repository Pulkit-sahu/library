# Library Management API (Flask)

Simple backend for library operations:
- Register/login users (JWT)
- Role-based actions for librarians
- Add/delete books, browse books
- Cart, checkout (issue books), save for later
- Book report (times issued)

## Tech
- Flask, SQLAlchemy, Flask-JWT-Extended, MySQL (or SQLite for local)

## Setup
See `.env.example` for environment variables.

Install:
pip install -r requirements.txt


## Endpoints
- `POST /auth/register` — body: `{name,email,password,role?}`
- `POST /auth/login` — body: `{email,password}` returns `access_token`
- `POST /books` — add book (librarian only)
- `DELETE /books/<id>` — delete book (librarian only)
- `GET /books` — list books (params: `sort=most_issued|least_issued|author`)
- `GET /books/report` — report (librarian only)
- `POST /cart/add` — add book to cart (authenticated)
- `POST /cart/checkout` — checkout (authenticated)
- `POST /cart/save` — save book for later (authenticated)

## Notes
- JWT token must be sent as `Authorization: Bearer <token>`
- Issue return date default is 14 days
- `issue_count` on `Book` increments on checkout

## Optional
- Postman collection included as `postman_collection.json`
- Consider adding pagination and input validation for production
