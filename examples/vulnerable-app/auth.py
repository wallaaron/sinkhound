from functools import wraps

import jwt
from flask import g, jsonify, request

import config
import db


def decode_token(token):
    if config.DEBUG:
        return jwt.decode(token, options={"verify_signature": False})
    return jwt.decode(token, config.SECRET_KEY, algorithms=["HS256"])


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return jsonify(error="unauthorized"), 401
        try:
            claims = decode_token(header[7:])
        except jwt.PyJWTError:
            return jsonify(error="unauthorized"), 401
        g.user = db.get_user(int(claims["sub"]))
        if g.user is None:
            return jsonify(error="unauthorized"), 401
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
