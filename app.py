import sqlite3
from flask import Flask, request, jsonify, render_template, redirect, url_for, session
from library_logic import evaluate_student_borrowing

app = Flask(__name__)
app.secret_key = "unilib_sqe_secret_2026"
DB_NAME = "library.db"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    # Users Table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'student'
        )
    """)

    # Books Table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isbn TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Available',
            issued_to TEXT DEFAULT NULL,
            days_overdue INTEGER DEFAULT 0
        )
    """)

    # Default Accounts
    cur.execute("INSERT OR IGNORE INTO users (student_id, name, password, role) VALUES (?, ?, ?, ?)",
                ("22P-9001", "Ali Khan", "Pass@123", "student"))
    cur.execute("INSERT OR IGNORE INTO users (student_id, name, password, role) VALUES (?, ?, ?, ?)",
                ("admin", "Chief Librarian", "Admin@123", "admin"))

    # Default Sample Books
    sample_books = [
        ("978-0132350884", "Clean Code", "Robert C. Martin", "Software Engineering", "Available", None, 0),
        ("978-0201633610", "Design Patterns", "Erich Gamma", "Computer Science", "Issued", "22P-9001", 3),
        ("978-0131103627", "The C Programming Language", "Brian Kernighan", "Programming", "Available", None, 0)
    ]
    for b in sample_books:
        cur.execute("""
            INSERT OR IGNORE INTO books (isbn, title, author, category, status, issued_to, days_overdue)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, b)

    conn.commit()
    conn.close()


# ==================== WEB INTERFACE ROUTES ====================

@app.route("/", methods=["GET"])
def home():
    if not session.get("student_id"):
        return render_template("login.html", msg=request.args.get("msg"), msg_type=request.args.get("type", "error"))

    search_q = request.args.get("q", "").strip()
    cat_filter = request.args.get("category", "").strip()

    conn = get_db()
    sql = "SELECT * FROM books WHERE 1=1"
    params = []

    if search_q:
        sql += " AND (title LIKE ? OR author LIKE ? OR isbn LIKE ?)"
        params.extend([f"%{search_q}%", f"%{search_q}%", f"%{search_q}%"])
    if cat_filter:
        sql += " AND category = ?"
        params.append(cat_filter)

    books = [dict(r) for r in conn.execute(sql, params).fetchall()]

    # Calculate current user's borrowing status using White-Box function
    user_books = conn.execute(
        "SELECT title, days_overdue, 0 as returned FROM books WHERE issued_to = ? AND status = 'Issued'",
        (session["student_id"],)
    ).fetchall()
    conn.close()

    borrow_summary = evaluate_student_borrowing([dict(ub) for ub in user_books])

    return render_template(
        "dashboard.html",
        books=books,
        summary=borrow_summary,
        search_q=search_q,
        cat_filter=cat_filter,
        msg=request.args.get("msg"),
        msg_type=request.args.get("type", "success")
    )


@app.route("/register", methods=["POST"])
def register():
    student_id = request.form.get("student_id", "").strip()
    name = request.form.get("name", "").strip()
    password = request.form.get("password", "").strip()

    # INTENTIONAL DEFECT #1 (For Task 3 Defect Report):
    # Form states Student ID must be 8 characters (e.g., 22P-9001), but backend does not validate length/format!
    if len(password) < 6:
        return redirect(url_for("home", msg="Password must be at least 6 characters long.", type="error"))

    conn = get_db()
    try:
        conn.execute("INSERT INTO users (student_id, name, password) VALUES (?, ?, ?)", (student_id, name, password))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return redirect(url_for("home", msg="Student ID already registered.", type="error"))
    conn.close()
    return redirect(url_for("home", msg="Account created! Please log in.", type="success"))


@app.route("/login", methods=["POST"])
def login():
    student_id = request.form.get("student_id", "").strip()
    password = request.form.get("password", "").strip()

    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE student_id = ? AND password = ?", (student_id, password)).fetchone()
    conn.close()

    if user:
        session["student_id"] = user["student_id"]
        session["name"] = user["name"]
        session["role"] = user["role"]
        return redirect(url_for("home", msg=f"Welcome back, {user['name']}!", type="success"))
    return redirect(url_for("home", msg="Invalid Student ID or Password.", type="error"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home", msg="Logged out successfully.", type="success"))


@app.route("/books/add", methods=["POST"])
def add_book():
    if not session.get("student_id"):
        return redirect(url_for("home"))

    isbn = request.form.get("isbn", "").strip()
    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()
    category = request.form.get("category", "Computer Science").strip()

    # Boundary Validation: Title must be 3 to 60 chars; ISBN must be 10 to 14 chars
    if len(title) < 3 or len(title) > 60:
        return redirect(url_for("home", msg="Book Title must be between 3 and 60 characters.", type="error"))
    if len(isbn) < 10 or len(isbn) > 14:
        return redirect(url_for("home", msg="ISBN must be between 10 and 14 characters.", type="error"))

    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO books (isbn, title, author, category, status) VALUES (?, ?, ?, ?, 'Available')",
            (isbn, title, author, category)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return redirect(url_for("home", msg="A book with this ISBN already exists.", type="error"))
    conn.close()
    return redirect(url_for("home", msg="Book added to catalog.", type="success"))


@app.route("/books/issue/<int:book_id>", methods=["POST"])
def issue_book(book_id):
    if not session.get("student_id"):
        return redirect(url_for("home"))

    conn = get_db()
    book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    if book and book["status"] == "Available":
        conn.execute("UPDATE books SET status = 'Issued', issued_to = ?, days_overdue = 0 WHERE id = ?",
                     (session["student_id"], book_id))
        conn.commit()
        msg, mtype = f"Issued '{book['title']}' to {session['student_id']}.", "success"
    else:
        msg, mtype = "Book is currently not available for issue.", "error"
    conn.close()
    return redirect(url_for("home", msg=msg, type=mtype))


@app.route("/books/return/<int:book_id>", methods=["POST"])
def return_book(book_id):
    if not session.get("student_id"):
        return redirect(url_for("home"))

    conn = get_db()
    book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    if book and book["status"] == "Issued":
        conn.execute("UPDATE books SET status = 'Available', issued_to = NULL, days_overdue = 0 WHERE id = ?", (book_id,))
        conn.commit()
        msg, mtype = f"Returned '{book['title']}' successfully.", "success"
    else:
        msg, mtype = "Invalid return action.", "error"
    conn.close()
    return redirect(url_for("home", msg=msg, type=mtype))


@app.route("/books/delete/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    if not session.get("student_id"):
        return redirect(url_for("home"))

    conn = get_db()
    # INTENTIONAL DEFECT #2 (For Task 3 Defect Report):
    # Deletes book even if its status is currently 'Issued' to a student!
    conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("home", msg="Book removed from catalog.", type="success"))


# ==================== REST APIs (FOR POSTMAN & JMETER) ====================

@app.route("/api/books", methods=["GET"])
def api_get_books():
    conn = get_db()
    rows = conn.execute("SELECT * FROM books").fetchall()
    conn.close()
    return jsonify({"total": len(rows), "books": [dict(r) for r in rows]}), 200


@app.route("/api/books", methods=["POST"])
def api_add_book():
    data = request.get_json(silent=True) or {}
    isbn = str(data.get("isbn", "")).strip()
    title = str(data.get("title", "")).strip()
    author = str(data.get("author", "")).strip()
    category = str(data.get("category", "General")).strip()

    if len(title) < 3 or len(title) > 60:
        return jsonify({"error": "Title must be 3-60 characters"}), 400
    if len(isbn) < 10 or len(isbn) > 14:
        return jsonify({"error": "ISBN must be 10-14 characters"}), 400

    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO books (isbn, title, author, category, status) VALUES (?, ?, ?, ?, 'Available')",
            (isbn, title, author, category)
        )
        new_id = cur.lastrowid
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"error": "Duplicate ISBN"}), 409
    conn.close()
    return jsonify({"message": "Book created", "id": new_id, "isbn": isbn, "title": title, "status": "Available"}), 201


@app.route("/api/books/<int:book_id>", methods=["PUT"])
def api_update_book(book_id):
    data = request.get_json(silent=True) or {}
    conn = get_db()
    book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    if not book:
        conn.close()
        return jsonify({"error": "Book not found"}), 404

    title = data.get("title", book["title"])
    status = data.get("status", book["status"])
    category = data.get("category", book["category"])

    conn.execute("UPDATE books SET title = ?, status = ?, category = ? WHERE id = ?", (title, status, category, book_id))
    conn.commit()
    conn.close()
    return jsonify({"message": "Book updated", "id": book_id, "title": title, "status": status}), 200


@app.route("/api/books/<int:book_id>", methods=["DELETE"])
def api_delete_book(book_id):
    conn = get_db()
    book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    if not book:
        conn.close()
        return jsonify({"error": "Book not found"}), 404

    conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Book deleted", "id": book_id}), 200


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)