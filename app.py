from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS jobs(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company TEXT,
        position TEXT,
        status TEXT,
        date_applied TEXT,
        notes TEXT
    )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def index():
    conn = get_db()
    jobs = conn.execute("SELECT * FROM jobs").fetchall()
    conn.close()
    return render_template("index.html", jobs=jobs)

@app.route("/add", methods=["GET","POST"])
def add():
    if request.method == "POST":
        company = request.form["company"]
        position = request.form["position"]
        status = request.form["status"]
        notes = request.form["notes"]
        date_applied = datetime.now().strftime("%Y-%m-%d")

        conn = get_db()
        conn.execute(
            "INSERT INTO jobs (company,position,status,date_applied,notes) VALUES (?,?,?,?,?)",
            (company,position,status,date_applied,notes)
        )
        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("add.html")

@app.route("/delete/<int:id>")
def delete(id):
    conn = get_db()
    conn.execute("DELETE FROM jobs WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/edit/<int:id>", methods=["GET","POST"])
def edit(id):
    conn = get_db()

    if request.method == "POST":
        company = request.form["company"]
        position = request.form["position"]
        status = request.form["status"]
        notes = request.form["notes"]

        conn.execute("""
        UPDATE jobs
        SET company=?, position=?, status=?, notes=?
        WHERE id=?
        """,(company,position,status,notes,id))

        conn.commit()
        conn.close()

        return redirect("/")

    job = conn.execute("SELECT * FROM jobs WHERE id=?", (id,)).fetchone()
    conn.close()

    return render_template("edit.html", job=job)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)