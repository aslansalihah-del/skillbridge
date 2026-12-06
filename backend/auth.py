"""
auth.py
--------
Login security:
  * hash_password / check_password -> bcrypt (passwords are never stored as plain text)
  * make_token / read_token        -> JWT "login tokens" sent with every request
  * login_required                 -> decorator that protects API routes (admin=True for admin-only)
"""
import os
from datetime import datetime, timedelta, timezone
from functools import wraps

import bcrypt
import jwt
from flask import g, jsonify, request

from db import query

JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-change-me")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "abdulbasithyahiya05@gmail.com").strip().lower()


def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def check_password(password, hashed):
    try:
        return bcrypt.checkpw(password.encode(), hashed.encode())
    except ValueError:
        return False


def make_token(user):
    payload = {"sub": str(user["id"]), "role": user["role"],
               "exp": datetime.now(timezone.utc) + timedelta(days=7)}
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def read_token(token):
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        return None


def get_setting(key, default=""):
    row = query("SELECT value FROM settings WHERE key = ?", (key,), one=True)
    return row["value"] if row and row["value"] is not None else default


def login_required(admin=False):
    """Usage:  @login_required()  or  @login_required(admin=True)"""
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            header = request.headers.get("Authorization", "")
            data = read_token(header.replace("Bearer ", "", 1)) if header else None
            if not data:
                return jsonify(error="Please log in again."), 401
            user = query("SELECT * FROM users WHERE id = ?", (int(data["sub"]),), one=True)
            if not user:
                return jsonify(error="Account not found."), 401
            if user["is_blocked"]:
                return jsonify(error="Your account has been blocked. Contact support."), 403
            if admin and user["role"] != "admin":
                return jsonify(error="Admins only."), 403
            if user["role"] != "admin" and get_setting("maintenance_mode") == "1":
                return jsonify(error="SkillBridge is under maintenance. Please try again later."), 503
            g.user = user
            return view(*args, **kwargs)
        return wrapper
    return decorator
