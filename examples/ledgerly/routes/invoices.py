import os

from flask import Blueprint, abort, g, jsonify, render_template, request, send_file
from markupsafe import Markup

import config
import db
from auth import login_required

bp = Blueprint("invoices", __name__)


@bp.get("/invoices")
@login_required
def list_invoices():
    return jsonify(db.list_invoices(g.user["tenant_id"], request.args.get("sort", "date"), request.args.get("dir", "desc")))


@bp.post("/invoices")
@login_required
def create_invoice():
    body = request.get_json(force=True)
    invoice_id = db.execute(
        "INSERT INTO invoices (tenant_id, customer_name, total_cents, status, note, issued_on) "
        "VALUES (?, ?, ?, 'draft', ?, date('now'))",
        (g.user["tenant_id"], body["customer_name"][:120], int(body["total_cents"]), body.get("note", "")[:2000]),
    )
    return jsonify(id=invoice_id), 201


def _tenant_invoice(invoice_id):
    inv = db.one("SELECT * FROM invoices WHERE id = ? AND tenant_id = ?", (invoice_id, g.user["tenant_id"]))
    if inv is None:
        abort(404)
    return inv


@bp.get("/invoices/<int:invoice_id>/view")
@login_required
def view_invoice(invoice_id):
    inv = _tenant_invoice(invoice_id)
    lines = db.query("SELECT description, qty, unit_cents FROM invoice_lines WHERE invoice_id = ?", (invoice_id,))
    return render_template("invoice.html", invoice=inv, lines=lines, note=Markup(inv["note"] or ""))


@bp.get("/invoices/<int:invoice_id>/attachments/<int:attachment_id>")
@login_required
def download_attachment(invoice_id, attachment_id):
    _tenant_invoice(invoice_id)
    att = db.one("SELECT stored_name, filename FROM attachments WHERE id = ?", (attachment_id,))
    if att is None:
        abort(404)
    path = os.path.join(config.UPLOAD_ROOT, "attachments", att["stored_name"])
    return send_file(path, download_name=att["filename"], as_attachment=True)
