"""
LeafTrack-SG – Authentication Routes
Session-based auth using the shared SQLite database managed by db.py.

All database access goes through db.py which uses:
  - 30 s connection timeout
  - WAL journal mode
  - PRAGMA busy_timeout = 30 000 ms
This prevents "database is locked" errors under concurrent access.
"""
import hashlib
import sqlite3

from flask import Blueprint, request, jsonify, session

from database.db import create_user, get_user_by_email

auth_bp = Blueprint("auth", __name__)


# ── Password hashing ──────────────────────────────────────────────────────────
def _hash(password: str) -> str:
    """SHA-256 hash. Replace with bcrypt for production."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


# ── Endpoints ─────────────────────────────────────────────────────────────────

@auth_bp.route("/api/auth/signup", methods=["POST"])
def signup():
    """POST /api/auth/signup  —  body: {name, email, password}"""
    data = request.get_json(silent=True) or {}

    name     = (data.get("name", "") or "").strip()
    email    = (data.get("email", "") or "").strip().lower()
    password = (data.get("password", "") or "")

    # ── Validation ────────────────────────────────────────────────────────────
    if not name:
        return jsonify({"success": False, "error": "Name is required."}), 400
    if not email or "@" not in email or "." not in email:
        return jsonify({"success": False, "error": "Please enter a valid email address."}), 400
    if len(password) < 6:
        return jsonify({"success": False, "error": "Password must be at least 6 characters."}), 400

    # ── Create user ───────────────────────────────────────────────────────────
    try:
        user = create_user(name, email, _hash(password))
    except sqlite3.IntegrityError:
        return jsonify({"success": False,
                        "error": "An account with this email already exists."}), 409
    except Exception as e:
        return jsonify({"success": False,
                        "error": f"Registration failed: {e}"}), 500

    # ── Set session ───────────────────────────────────────────────────────────
    session["user_id"]    = user["id"]
    session["user_name"]  = user["name"]
    session["user_email"] = user["email"]

    return jsonify({
        "success":  True,
        "message":  f"Welcome, {name}!",
        "redirect": "/",
        "user":     {"id": user["id"], "name": user["name"], "email": user["email"]},
    }), 201


@auth_bp.route("/api/auth/login", methods=["POST"])
def login():
    """POST /api/auth/login  —  body: {email, password}"""
    data = request.get_json(silent=True) or {}

    email    = (data.get("email", "") or "").strip().lower()
    password = (data.get("password", "") or "")

    if not email or not password:
        return jsonify({"success": False,
                        "error": "Email and password are required."}), 400

    try:
        user = get_user_by_email(email)
    except Exception as e:
        return jsonify({"success": False, "error": f"Login failed: {e}"}), 500

    if not user or user.get("password") != _hash(password):
        return jsonify({"success": False,
                        "error": "Invalid email or password."}), 401

    session["user_id"]    = user["id"]
    session["user_name"]  = user["name"]
    session["user_email"] = user["email"]

    return jsonify({
        "success":  True,
        "message":  f"Welcome back, {user['name']}!",
        "redirect": "/",
        "user":     {"id": user["id"], "name": user["name"], "email": user["email"]},
    }), 200


@auth_bp.route("/api/auth/logout", methods=["POST"])
def logout():
    """POST /api/auth/logout"""
    session.clear()
    return jsonify({"success": True, "message": "Logged out."}), 200


@auth_bp.route("/api/auth/me", methods=["GET"])
def me():
    """GET /api/auth/me — returns current session user, or logged_in: false."""
    if "user_id" in session:
        return jsonify({
            "logged_in": True,
            "user": {
                "id":    session["user_id"],
                "name":  session["user_name"],
                "email": session["user_email"],
            },
        }), 200
    return jsonify({"logged_in": False}), 200
