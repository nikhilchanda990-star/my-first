from flask import Flask, request, jsonify, g, render_template
import sqlite3, os

app = Flask(__name__)
DB_FILE = "contacts.db"

# --- DB Connection ---
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_FILE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db:
        db.close()

# --- Initialize DB ---
def init_db():
    if not os.path.exists(DB_FILE):
        conn = sqlite3.connect(DB_FILE)
        conn.execute("""
        CREATE TABLE contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        conn.commit()
        conn.close()
        print("Database created.")

# --- Routes ---
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/contacts", methods=["POST"])
def add_contact():
    data = request.get_json()
    db = get_db()
    cur = db.cursor()
    cur.execute("INSERT INTO contacts (name, phone, email) VALUES (?, ?, ?)",
                (data["name"], data.get("phone"), data.get("email")))
    db.commit()
    return jsonify({"id": cur.lastrowid, "message": "Contact added"}), 201

@app.route("/api/contacts", methods=["GET"])
def view_contacts():
    q = request.args.get("q", "")
    db = get_db()
    cur = db.cursor()
    if q:
        cur.execute("SELECT * FROM contacts WHERE name LIKE ?", (f"%{q}%",))
    else:
        cur.execute("SELECT * FROM contacts ORDER BY name")
    rows = [dict(row) for row in cur.fetchall()]
    return jsonify(rows)

@app.route("/api/contacts/<int:id>", methods=["PUT"])
def update_contact(id):
    data = request.get_json()
    db = get_db()
    db.execute("UPDATE contacts SET name=?, phone=?, email=? WHERE id=?",
               (data["name"], data.get("phone"), data.get("email"), id))
    db.commit()
    return jsonify({"message": "Contact updated"})

@app.route("/api/contacts/<int:id>", methods=["DELETE"])
def delete_contact(id):
    db = get_db()
    db.execute("DELETE FROM contacts WHERE id=?", (id,))
    db.commit()
    return jsonify({"message": "Contact deleted"})

# --- Run ---
if __name__ == "__main__":
    init_db()
    app.run(debug=True)