import os
import re
import subprocess

import yaml
from flask import Blueprint, abort, g, jsonify, request, send_file

import config
from auth import login_required

bp = Blueprint("files", __name__)

THUMB_ID = re.compile(r"^[a-f0-9]{32}$")


@bp.get("/files/<path:name>")
@login_required
def serve_file(name):
    base = os.path.realpath(os.path.join(config.UPLOAD_ROOT, str(g.user["tenant_id"])))
    target = os.path.realpath(os.path.join(base, name))
    if not target.startswith(base + os.sep) or not os.path.isfile(target):
        abort(404)
    return send_file(target)


@bp.post("/files/<file_id>/thumbnail")
@login_required
def thumbnail(file_id):
    if not THUMB_ID.match(file_id):
        abort(400)
    src = os.path.join(config.UPLOAD_ROOT, str(g.user["tenant_id"]), file_id)
    dst = src + ".thumb.png"
    subprocess.run(["convert", src + "[0]", "-thumbnail", "256x256", dst], check=True, timeout=20)
    return jsonify(thumbnail=os.path.basename(dst))


@bp.post("/settings/import")
@login_required
def import_settings():
    data = yaml.safe_load(request.get_data(cache=False, as_text=True)[:65536])
    if not isinstance(data, dict):
        return jsonify(error="expected a mapping"), 400
    allowed = {k: data[k] for k in ("currency", "locale", "invoice_prefix") if k in data}
    return jsonify(imported=allowed)
