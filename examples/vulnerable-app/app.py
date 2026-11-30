import os
import uuid
from urllib.parse import urlparse

import requests
import yaml
from flask import Flask, abort, g, jsonify, redirect, render_template, request, send_file, send_from_directory

import config
import db
import signing
from auth import admin_required, login_required

app = Flask(__name__)
app.config["SECRET_KEY"] = config.SECRET_KEY


@app.get("/search")
def search():
    term = request.args.get("q", "")
    return jsonify(db.search_products(term))


@app.get("/api/users/<int:user_id>")
@login_required
def user_profile(user_id):
    user = db.get_user(user_id)
    if user is None:
        abort(404)
    return jsonify(id=user["id"], display_name=user["display_name"])


@app.patch("/api/profile")
@login_required
def update_profile():
    db.update_user(g.user["id"], request.get_json(force=True))
    return jsonify(ok=True)


@app.get("/api/invoices/<int:invoice_id>")
@login_required
def invoice(invoice_id):
    inv = db.get_invoice(invoice_id)
    if inv is None:
        abort(404)
    return jsonify(inv)


@app.get("/api/preview")
@login_required
def link_preview():
    url = request.args.get("url", "")
    host = urlparse(url).hostname or ""
    if host in config.BLOCKED_HOSTS:
        return jsonify(error="blocked"), 400
    resp = requests.get(url, timeout=5)
    return jsonify(status=resp.status_code, body=resp.text[:500])


@app.get("/download")
@login_required
def download():
    name = request.args.get("name", "")
    return send_file(os.path.join(config.UPLOAD_DIR, name))


@app.get("/files/<path:filename>")
@login_required
def files(filename):
    return send_from_directory(config.UPLOAD_DIR, filename)


@app.post("/api/avatar")
@login_required
def avatar():
    f = request.files["file"]
    stored = f"{uuid.uuid4().hex}.png"
    f.save(os.path.join(config.UPLOAD_DIR, stored))
    return jsonify(file=stored)


@app.get("/go")
def go():
    target = request.args.get("next", "/dashboard")
    if target not in config.ALLOWED_REDIRECTS:
        target = "/dashboard"
    return redirect(target)


@app.post("/api/redeem")
@login_required
def redeem():
    code = request.get_json(force=True).get("code", "")
    coupon = db.get_coupon(code)
    if coupon is None or coupon["used"]:
        return jsonify(error="invalid coupon"), 400
    db.mark_coupon_used(code, g.user["id"])
    return jsonify(ok=True)


@app.post("/api/import")
@login_required
def import_settings():
    settings = yaml.load(request.data, Loader=yaml.FullLoader)
    return jsonify(imported=list(settings.keys()))


@app.post("/api/comments")
@login_required
def comment():
    db.add_comment(g.user["id"], request.get_json(force=True).get("body", ""))
    return jsonify(ok=True)


@app.get("/admin/comments")
@admin_required
def admin_comments():
    return render_template("comments.html", comments=db.list_comments())


@app.post("/admin/webhook-test")
@admin_required
def webhook_test():
    sig = signing.sign_webhook(request.data)
    return jsonify(signature=sig.hex())


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=config.DEBUG)
