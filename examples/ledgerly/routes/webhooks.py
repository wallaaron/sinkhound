import hashlib
import hmac
import ipaddress
import socket
from urllib.parse import urlparse

from flask import Blueprint, g, jsonify, request

import config
import db
from auth import login_required

bp = Blueprint("webhooks", __name__)


def _is_public(url):
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        return False
    try:
        addrs = {info[4][0] for info in socket.getaddrinfo(parsed.hostname, 443)}
    except socket.gaierror:
        return False
    return all(ipaddress.ip_address(a).is_global for a in addrs)


@bp.post("/webhooks")
@login_required
def register_webhook():
    url = request.get_json(force=True).get("url", "")
    if not _is_public(url):
        return jsonify(error="webhook URL must be a public https endpoint"), 400
    wid = db.execute("INSERT INTO webhooks (tenant_id, url, active) VALUES (?, ?, 1)", (g.user["tenant_id"], url))
    return jsonify(id=wid), 201


@bp.post("/inbound/payments")
def inbound_payment():
    raw = request.get_data()
    expected = hmac.new(config.WEBHOOK_INBOUND_SECRET.encode(), raw, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, request.headers.get("X-Signature", "")):
        return jsonify(error="bad signature"), 401
    event = request.get_json(force=True)
    db.execute("UPDATE invoices SET status = 'paid' WHERE id = ? AND status = 'sent'", (int(event["invoice_id"]),))
    return jsonify(ok=True)
