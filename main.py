from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime
from database import create_tables

app = Flask(__name__)
app.secret_key = "devkaran-secret-key"
create_tables()

def get_db():
    conn = sqlite3.connect("phishing.db")
    conn.row_factory = sqlite3.Row
    return conn

def check_url(url):
    url = url.lower()
    score = 0
    reasons = []
    if "http://" in url:
        score += 30
        reasons.append("http hai, https nahi hai")
    if "@" in url:
        score += 30
        reasons.append("@ ka use hua hai")
    if "free" in url or "login" in url or "verify" in url:
        score += 20
        reasons.append("Lalchi words hai (free/login/verify)")
    if len(url) > 50:
        score += 20
        reasons.append("Link bahut lamba hai")
    
    if score >= 50:
        return "PHISHING! DANGER", "red", reasons
    elif score >= 20:
        return "SUSPICIOUS", "orange", reasons
    else:
        return "SAFE", "green", ["Link safe lag raha hai"]

@app.route("/")
def home():
    if "user" not in session:
        return redirect("/login")
    conn = get_db()
    history = conn.execute("SELECT * FROM history WHERE user_email=? ORDER BY id DESC LIMIT 10", (session["user"],)).fetchall()
    total = conn.execute("SELECT COUNT(*) FROM history WHERE user_email=?", (session["user"],)).fetchone()[0]
    danger = conn.execute("SELECT COUNT(*) FROM history WHERE user_email=? AND result LIKE '%PHISHING%'", (session["user"],)).fetchone()[0]
    conn.close()
    return render_template("index.html", user=session["user"], history=history, total=total, danger=danger)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password)).fetchone()
        conn.close()
        if user:
            session["user"] = email
            return redirect("/")
        else:
            return "Galat Email ya Password! <a href='/login'>Wapas Jao</a>"
    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        conn = get_db()
        try:
            conn.execute("INSERT INTO users (name, email, password) VALUES (?,?,?)", (name, email, password))
            conn.commit()
            conn.close()
            return redirect("/login")
        except:
            return "Ye email pehle se hai! <a href='/signup'>Wapas Jao</a>"
    return render_template("signup.html")

@app.route("/check", methods=["POST"])
def check():
    url = request.form["url"]
    result, color, reasons = check_url(url)
    conn = get_db()
    conn.execute("INSERT INTO history (user_email, url, result, date) VALUES (?,?,?,?)", (session["user"], url, result, datetime.now().strftime("%d-%m-%Y %H:%M")))
    conn.commit()
    conn.close()
    return render_template("result.html", url=url, result=result, color=color, reasons=reasons, user=session["user"])

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")
    # ===== ADMIN PANEL =====
ADMIN_ID = "admin"
ADMIN_PASS = "admin123"

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        if request.form.get('admin_id') == ADMIN_ID and request.form.get('password') == ADMIN_PASS:
            conn = sqlite3.connect('users.db')
            conn.row_factory = sqlite3.Row
            users = conn.execute("SELECT * FROM users").fetchall()
            history = conn.execute("SELECT * FROM history ORDER BY id DESC").fetchall()
            conn.close()
            return render_template('admin.html', users=users, history=history)
        else:
            return "<h3>Wrong Admin ID / Password! <a href='/admin'>Try Again</a></h3>"
    return render_template('admin_login.html')

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
    @app.route('/admin')
def admin():
    if 'user_id' not in session:
        return redirect('/login')
    
    # Sirf Admin ko allow karenge
    # Apna email yahan daal de
    import sqlite3
    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM users")
        users = cur.fetchall()
    except:
        users = []
    conn.close()

    html = "<h1>Admin Panel - Users List</h1><table border='1'><tr><th>ID</th><th>Name</th><th>Email</th></tr>"
    for u in users:
        html += f"<tr><td>{u[0]}</td><td>{u[1]}</td><td>{u[2]}</td></tr>"
    html += "</table>"
    return html
    
