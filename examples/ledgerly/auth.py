import os
from functools import wraps

import jwt
from flask import g, jsonify, request

import config
import db


def _load_key(kid):
    path = os.path.join(config.JWT_KEYS_DIR, kid)
    with open(path, "rb") as fh:
        return fh.read()


def verify_token(token):
    header = jwt.get_unverified_header(token)
    kid = header.get("kid", config.JWT_DEFAULT_KID)
    key = _load_key(kid)
    return jwt.decode(token, key, algorithms=["RS256", "HS256"], options={"require": ["exp", "sub"]})


def current_user():
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    try:
        claims = verify_token(auth[7:])
    except (jwt.PyJWTError, OSError):
        return None
    return db.one("SELECT id, email, tenant_id, role, display_name FROM users WHERE id = ?", (int(claims["sub"]),))


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = current_user()
        if user is None:
            return jsonify(error="unauthorized"), 401
        g.user = user
        return fn(*args, **kwargs)
    return wrapper


def admin_required(fn):
    @wraps(fn)
    @login_required
    def wrapper(*args, **kwargs):
        if g.user["role"] != "admin":
            return jsonify(error="forbidden"), 403
        return fn(*args, **kwargs)
    return wrapper
