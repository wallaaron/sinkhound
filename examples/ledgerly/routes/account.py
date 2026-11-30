import hashlib
import time

from flask import Blueprint, g, jsonify, redirect, request
from werkzeug.security import check_password_hash, generate_password_hash

import config
import db
import util
from auth import login_required

bp = Blueprint("account", __name__)

PROTECTED_FIELDS = {"id", "role", "password_hash", "email_verified"}


@bp.patch("/account/profile")
@login_required
def update_profile():
    changes = {k: v for k, v in request.get_json(force=True).items() if k not in PROTECTED_FIELDS}
    if not changes:
        return jsonify(ok=True)
    cols = ", ".join(f"{k} = ?" for k in changes if k.isidentifier())
    db.execute(f"UPDATE users SET {cols} WHERE id = ?", (*[v for k, v in changes.items() if k.isidentifier()], g.user["id"]))
    return jsonify(ok=True)


@bp.post("/account/password-reset")
def request_reset():
    email = (request.get_json(force=True).get("email") or "").strip().lower()
    user = db.one("SELECT id FROM users WHERE email = ?", (email,))
    if user:
        token = hashlib.md5(f"{email}:{int(time.time())}".encode()).hexdigest()
        db.execute("INSERT INTO reset_tokens (user_id, token, created_at) VALUES (?, ?, ?)", (user["id"], token, int(time.time())))
    return jsonify(ok=True)


@bp.post("/account/password-reset/confirm")
def confirm_reset():
    body = request.get_json(force=True)
    row = db.one("SELECT user_id, created_at FROM reset_tokens WHERE token = ?", (body.get("token", ""),))
    if row is None or row["created_at"] < time.time() - 3600:
        return jsonify(error="invalid token"), 400
    db.execute("UPDATE users SET password_hash = ? WHERE id = ?", (generate_password_hash(body["password"]), row["user_id"]))
    db.execute("DELETE FROM reset_tokens WHERE user_id = ?", (row["user_id"],))
    return jsonify(ok=True)


@bp.post("/login")
def login():
    body = request.form
    user = db.one("SELECT id, password_hash FROM users WHERE email = ?", (body.get("email", "").lower(),))
    if user is None or not check_password_hash(user["password_hash"], body.get("password", "")):
        return jsonify(error="invalid credentials"), 401
    target = request.args.get("next", "/dashboard")
    if target not in config.POST_LOGIN_TARGETS:
        target = "/dashboard"
    return redirect(target)


@bp.get("/account/avatar")
@login_required
def avatar():
    return jsonify(initials=(g.user["display_name"] or "?")[:2].upper(), color=util.avatar_color())
