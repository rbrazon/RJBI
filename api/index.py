"""
Hustler — Python Flask Backend
==============================
- Real signup: gumagawa ng acc record sa SQLite (with hashed password)
- Real login: hindi ka papasukin kapag mali ang password / walang acc
- Persistent state per user (kahit nag-change tab / refresh, hindi nagre-reset)

Patakbuhin (after `python build_html.py`):
    pip install flask
    python app.py
Tapos buksan: http://127.0.0.1:5000
"""

from flask import Flask, request, jsonify, session, render_template, redirect, url_for
import sqlite3
import json
import os
import re
import hashlib
import secrets
from datetime import timedelta
from functools import wraps

# ---------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------
APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join("/tmp", "hustler.db")  # Use /tmp for Vercel serverless

SEED_USERNAME = "chiz"
SEED_EMAIL    = "chiz@hustler.io"
SEED_DISPLAY  = "chiz"
SEED_INITIALS = "CH"
SEED_PASSWORD = "chiz1234"

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

app = Flask(__name__, template_folder="../templates", static_folder="../static")
app.secret_key = "hustler-secret-key-change-me-in-production"
app.permanent_session_lifetime = timedelta(days=30)


# ---------------------------------------------------------------------
# DATABASE
# ---------------------------------------------------------------------
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username      TEXT PRIMARY KEY,
            email         TEXT UNIQUE NOT NULL,
            display       TEXT,
            initials      TEXT,
            password_hash TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            created_at    TEXT DEFAULT (datetime('now'))
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS user_state (
            username TEXT PRIMARY KEY,
            data     TEXT NOT NULL,
            FOREIGN KEY (username) REFERENCES users(username)
        )
    """)
    conn.commit()

    # Seed default chiz account
    c.execute("SELECT 1 FROM users WHERE username = ?", (SEED_USERNAME,))
    if c.fetchone() is None:
        salt = secrets.token_hex(16)
        c.execute(
            "INSERT INTO users (username, email, display, initials, password_hash, password_salt) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (SEED_USERNAME, SEED_EMAIL, SEED_DISPLAY, SEED_INITIALS,
             _hash_password(SEED_PASSWORD, salt), salt),
        )
        c.execute(
            "INSERT INTO user_state (username, data) VALUES (?, ?)",
            (SEED_USERNAME, json.dumps(_default_state())),
        )
        conn.commit()
    conn.close()


def _hash_password(password: str, salt: str) -> str:
    """PBKDF2-HMAC-SHA256, stdlib only."""
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    )
    return dk.hex()


def _default_state():
    return {
        "currentSection": "discover",
        "currentTab":     "tab-overview",
        "userType":       "independent",
        "quizAnswers":    [],
        "availCells":     [],
        "selectedRole":   None,
        "platforms":      [],
        "tutorials":      [],
        "completedQuiz":  False,
    }


# ---------------------------------------------------------------------
# AUTH HELPERS
# ---------------------------------------------------------------------
def current_user():
    return session.get("username")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user():
            if request.path.startswith("/api/"):
                return jsonify({"ok": False, "error": "not_authenticated"}), 401
            return redirect(url_for("index"))
        return view(*args, **kwargs)
    return wrapped


def _user_dict(row):
    return {
        "username": row["username"],
        "email":    row["email"],
        "display":  row["display"],
        "initials": row["initials"],
    }


def _user_by_email(email):
    conn = get_db()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email.lower(),)).fetchone()
    conn.close()
    return row


def _user_by_username(username):
    conn = get_db()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return row


def _make_username_from_email(email):
    base = re.sub(r"[^a-z0-9_]", "", email.split("@")[0].lower()) or "user"
    candidate = base
    i = 1
    while _user_by_username(candidate) is not None:
        i += 1
        candidate = f"{base}{i}"
    return candidate


def load_state(username):
    conn = get_db()
    row = conn.execute("SELECT data FROM user_state WHERE username = ?", (username,)).fetchone()
    conn.close()
    if not row:
        return {}
    try:
        return json.loads(row["data"])
    except (TypeError, ValueError):
        return {}


def save_state(username, state_dict):
    conn = get_db()
    conn.execute(
        "INSERT INTO user_state (username, data) VALUES (?, ?) "
        "ON CONFLICT(username) DO UPDATE SET data = excluded.data",
        (username, json.dumps(state_dict)),
    )
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------
# ROUTES
# ---------------------------------------------------------------------
@app.route("/")
def index():
    tpl = os.path.join(APP_DIR, "..", "templates", "index.html")
    if not os.path.exists(tpl):
        return ("<h2 style='font-family:sans-serif'>Hustler setup needed</h2>"
                "<p>Wala pang <code>templates/index.html</code>. "
                "Tumakbo muna: <code>python build_html.py</code> "
                "kasama ang iyong original <code>index.html</code> sa parehong folder.</p>"), 500
    return render_template("index.html")


@app.route("/api/signup", methods=["POST"])
def api_signup():
    data  = request.get_json(silent=True) or {}
    first = (data.get("first") or "").strip()
    last  = (data.get("last") or "").strip()
    email = (data.get("email") or "").strip().lower()
    pw    = data.get("password") or ""

    if not (first and last and email and pw):
        return jsonify({"ok": False, "error": "missing_fields"}), 400
    if not EMAIL_RE.match(email):
        return jsonify({"ok": False, "error": "invalid_email"}), 400
    if len(pw) < 8:
        return jsonify({"ok": False, "error": "weak_password"}), 400
    if _user_by_email(email) is not None:
        return jsonify({"ok": False, "error": "email_exists"}), 409

    username = _make_username_from_email(email)
    display  = f"{first} {last}".strip()
    initials = ((first[:1] + last[:1]) or username[:2]).upper()
    salt     = secrets.token_hex(16)
    pwhash   = _hash_password(pw, salt)

    conn = get_db()
    conn.execute(
        "INSERT INTO users (username, email, display, initials, password_hash, password_salt) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (username, email, display, initials, pwhash, salt),
    )
    conn.execute(
        "INSERT INTO user_state (username, data) VALUES (?, ?)",
        (username, json.dumps(_default_state())),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()

    session.permanent = True
    session["username"] = username
    return jsonify({"ok": True, "user": _user_dict(row)})


@app.route("/api/login", methods=["POST"])
def api_login():
    data  = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    pw    = data.get("password") or ""

    if not (email and pw):
        return jsonify({"ok": False, "error": "missing_fields"}), 400

    row = _user_by_email(email)
    if row is None:
        return jsonify({"ok": False, "error": "no_such_user"}), 401

    expected = row["password_hash"]
    actual   = _hash_password(pw, row["password_salt"])
    if not secrets.compare_digest(expected, actual):
        return jsonify({"ok": False, "error": "wrong_password"}), 401

    session.permanent = True
    session["username"] = row["username"]
    return jsonify({"ok": True, "user": _user_dict(row)})


@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"ok": True})


@app.route("/api/me", methods=["GET"])
def api_me():
    u = current_user()
    if not u:
        return jsonify({"ok": True, "authenticated": False})
    row = _user_by_username(u)
    if row is None:
        session.clear()
        return jsonify({"ok": True, "authenticated": False})
    return jsonify({
        "ok": True,
        "authenticated": True,
        "user":  _user_dict(row),
        "state": load_state(u),
    })


@app.route("/api/state", methods=["GET"])
@login_required
def api_state_get():
    return jsonify({"ok": True, "state": load_state(current_user())})


@app.route("/api/state", methods=["POST"])
@login_required
def api_state_save():
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict):
        return jsonify({"ok": False, "error": "invalid_payload"}), 400
    save_state(current_user(), data)
    return jsonify({"ok": True})


@app.route("/api/state/patch", methods=["POST"])
@login_required
def api_state_patch():
    patch = request.get_json(silent=True) or {}
    if not isinstance(patch, dict):
        return jsonify({"ok": False, "error": "invalid_payload"}), 400
    cur = load_state(current_user())
    cur.update(patch)
    save_state(current_user(), cur)
    return jsonify({"ok": True, "state": cur})


@app.route("/api/quiz", methods=["POST"])
@login_required
def api_quiz_submit():
    payload = request.get_json(silent=True) or {}
    answers = payload.get("answers", [])
    if not isinstance(answers, list):
        return jsonify({"ok": False, "error": "invalid_answers"}), 400
    ind = sum(1 for a in answers if a == "ind")
    user_type = "independent" if ind >= 2 else "dependent"
    cur = load_state(current_user())
    cur["quizAnswers"]   = answers
    cur["userType"]      = user_type
    cur["completedQuiz"] = True
    save_state(current_user(), cur)
    return jsonify({"ok": True, "userType": user_type})


# ---------------------------------------------------------------------
# INIT
# ---------------------------------------------------------------------
init_db()


# ---------------------------------------------------------------------
# VERCEL HANDLER
# ---------------------------------------------------------------------
def handler(request):
    from werkzeug.wrappers import Request
    from werkzeug.test import EnvironBuilder
    from io import BytesIO

    # Convert Vercel request to WSGI environ
    builder = EnvironBuilder(
        method=request.get('method', 'GET'),
        path=request.get('path', '/'),
        query_string=request.get('query', ''),
        headers=request.get('headers', {}),
        data=request.get('body', ''),
    )
    environ = builder.get_environ()

    # Capture response
    response_data = []
    def start_response(status, headers, exc_info=None):
        response_data.append((status, headers))

    # Call Flask app
    try:
        result = app(environ, start_response)
        body = b''.join(result)
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'error': str(e)})
        }

    if not response_data:
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'error': 'No response from app'})
        }

    status, headers = response_data[0]
    status_code = int(status.split()[0])

    response_headers = {k: v for k, v in headers}

    # Handle binary data
    if isinstance(body, bytes):
        # For binary responses, return base64 encoded
        import base64
        response_headers['Content-Type'] = response_headers.get('Content-Type', 'application/octet-stream')
        return {
            'statusCode': status_code,
            'headers': response_headers,
            'body': base64.b64encode(body).decode('utf-8'),
            'isBase64Encoded': True
        }
    else:
        return {
            'statusCode': status_code,
            'headers': response_headers,
            'body': body
        }