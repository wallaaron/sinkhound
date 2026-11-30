from flask import Blueprint, g, jsonify, request

import db
from auth import login_required

bp = Blueprint("billing", __name__)


def get_balance(tenant_id):
    row = db.one("SELECT credit_cents FROM tenants WHERE id = ?", (tenant_id,))
    return row["credit_cents"] if row else 0


def set_balance(tenant_id, cents):
    db.execute("UPDATE tenants SET credit_cents = ? WHERE id = ?", (cents, tenant_id))


@bp.post("/billing/transfer")
@login_required
def transfer():
    body = request.get_json(force=True)
    amount = int(body.get("amount_cents", 0))
    to_tenant = int(body["to_tenant_id"])
    if amount <= 0:
        return jsonify(error="amount must be positive"), 400
    if db.one("SELECT id FROM tenants WHERE id = ?", (to_tenant,)) is None:
        return jsonify(error="unknown tenant"), 404
    from_balance = get_balance(g.user["tenant_id"])
    if from_balance < amount:
        return jsonify(error="insufficient credit"), 400
    set_balance(g.user["tenant_id"], from_balance - amount)
    set_balance(to_tenant, get_balance(to_tenant) + amount)
    db.execute(
        "INSERT INTO ledger (from_tenant, to_tenant, amount_cents, created_by) VALUES (?, ?, ?, ?)",
        (g.user["tenant_id"], to_tenant, amount, g.user["id"]),
    )
    return jsonify(ok=True)
