from flask import Blueprint, g, jsonify

import db
from auth import admin_required, login_required

bp = Blueprint("admin", __name__)
api = Blueprint("admin_api", __name__, url_prefix="/api/v1")


def _tenant_users():
    return db.query(
        "SELECT id, email, display_name, role, last_login_at FROM users WHERE tenant_id = ? ORDER BY email",
        (g.user["tenant_id"],),
    )


@bp.get("/admin/users")
@admin_required
def admin_users():
    return jsonify(_tenant_users())


@api.get("/users")
@login_required
def api_users():
    return jsonify(_tenant_users())


@api.get("/me")
@login_required
def api_me():
    return jsonify(g.user)
