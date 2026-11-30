from flask import Flask, render_template, request, jsonify, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from flask import session
import sqlite3

app = Flask(__name__)
app.secret_key = "quick-note-secret-key-change-this"
# Connect to database
def get_db():
    return sqlite3.connect("notes.db")

# Create notes table
def init_db():
    conn = get_db()

    # Create a table for users
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)

    # Create a table for notes
    conn.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            content TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
# Check whether the notes table already has a user_id column
    columns = [
        row[1] for row in conn.execute("PRAGMA table_info(notes)").fetchall()
    ]

    # Add user_id if it does not exist
    if "user_id" not in columns:
        conn.execute(
            "ALTER TABLE notes ADD COLUMN user_id INTEGER REFERENCES users(id)"
        )
    conn.commit()
    conn.close()

# Home page
@app.route("/")
def home():
    if "user_id" in session:
     return render_template("index.html")

    return render_template("welcome.html")
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        conn = get_db()

        try:
            conn.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hashed_password)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            return "Username already exists. Please choose another."

        conn.close()
        return "Registration successful!"

    return render_template("register.html")
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):
            session["user_id"] = user[0]
            session["username"] = user[1]
            return redirect(url_for("home"))

        return "Invalid username or password!"

    return render_template("login.html")
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# Get all notes
@app.route("/api/notes", methods=["GET"])
def get_notes():
    if "user_id" not in session:
        return jsonify({"error": "Please login"}), 401

    conn = get_db()
    rows = conn.execute(
        "SELECT id, content FROM notes WHERE user_id = ? ORDER BY id DESC",
        (session["user_id"],)
    ).fetchall()
    conn.close()

    return jsonify(rows)

# Save a note
@app.route("/api/notes", methods=["POST"])
def save_note():
    if "user_id" not in session:
        return jsonify({"error": "Please login"}), 401

    data = request.get_json()
    content = data.get("content", "").strip()

    if not content:
        return jsonify({"error": "Note cannot be empty"}), 400

    conn = get_db()
    conn.execute(
        "INSERT INTO notes (user_id, content) VALUES (?, ?)",
        (session["user_id"], content)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Note saved successfully!"})
@app.route("/api/notes/<int:note_id>", methods=["PUT"])
def edit_note(note_id):
    if "user_id" not in session:
        return jsonify({"error": "Please login"}), 401

    data = request.get_json()
    content = data.get("content", "").strip()

    if not content:
        return jsonify({"error": "Note cannot be empty"}), 400

    conn = get_db()

    result = conn.execute(
        "UPDATE notes SET content = ? WHERE id = ? AND user_id = ?",
        (content, note_id, session["user_id"])
    )

    conn.commit()
    updated = result.rowcount
    conn.close()

    if updated == 0:
        return jsonify({"error": "Note not found"}), 404

    return jsonify({"message": "Note updated successfully!"})
@app.route("/api/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):
    if "user_id" not in session:
        return jsonify({"error": "Please login"}), 401

    conn = get_db()

    result = conn.execute(
        "DELETE FROM notes WHERE id = ? AND user_id = ?",
        (note_id, session["user_id"])
    )

    conn.commit()
    deleted = result.rowcount
    conn.close()

    if deleted == 0:
        return jsonify({"error": "Note not found"}), 404

    return jsonify({"message": "Note deleted successfully!"})

init_db()

if __name__ == "__main__":
    app.run(debug=True)