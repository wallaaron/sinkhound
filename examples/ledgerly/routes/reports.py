import json
import time

from flask import Blueprint, abort, g, jsonify, request

import config
import db
from auth import login_required

bp = Blueprint("reports", __name__)

_cache = {}
REPORT_TYPES = {"revenue", "aging", "expenses"}
SAVED_REPORT_SORTS = {"issued_on", "total_cents", "customer_name"}


def _build(report_type, tenant_id, month):
    if report_type == "revenue":
        return db.query(
            "SELECT customer_name, SUM(total_cents) AS total FROM invoices "
            "WHERE tenant_id = ? AND strftime('%Y-%m', issued_on) = ? GROUP BY customer_name",
            (tenant_id, month),
        )
    if report_type == "aging":
        return db.query(
            "SELECT id, customer_name, total_cents, julianday('now') - julianday(issued_on) AS age_days "
            "FROM invoices WHERE tenant_id = ? AND status = 'sent'",
            (tenant_id,),
        )
    return db.query(
        "SELECT category, SUM(amount_cents) AS total FROM expenses "
        "WHERE tenant_id = ? AND strftime('%Y-%m', spent_on) = ? GROUP BY category",
        (tenant_id, month),
    )


@bp.get("/reports/<report_type>")
@login_required
def report(report_type):
    if report_type not in REPORT_TYPES:
        abort(404)
    month = request.args.get("month", time.strftime("%Y-%m"))
    key = f"report:{report_type}:{month}"
    hit = _cache.get(key)
    if hit and hit[0] > time.time():
        return jsonify(hit[1])
    data = _build(report_type, g.user["tenant_id"], month)
    _cache[key] = (time.time() + config.REPORT_CACHE_TTL, data)
    return jsonify(data)


@bp.post("/reports/saved")
@login_required
def create_saved():
    body = request.get_json(force=True)
    if body.get("sort") not in SAVED_REPORT_SORTS:
        return jsonify(error="invalid sort"), 400
    rid = db.execute(
        "INSERT INTO saved_reports (tenant_id, name, config) VALUES (?, ?, ?)",
        (g.user["tenant_id"], body["name"][:80], json.dumps({"sort": body["sort"], "status": body.get("status", "sent")})),
    )
    return jsonify(id=rid), 201


@bp.patch("/reports/saved/<int:report_id>")
@login_required
def update_saved(report_id):
    row = db.one("SELECT config FROM saved_reports WHERE id = ? AND tenant_id = ?", (report_id, g.user["tenant_id"]))
    if row is None:
        abort(404)
    cfg = json.loads(row["config"])
    cfg.update({k: v for k, v in request.get_json(force=True).items() if k in ("sort", "status")})
    db.execute("UPDATE saved_reports SET config = ? WHERE id = ?", (json.dumps(cfg), report_id))
    return jsonify(ok=True)
