from flask import Flask, g, request

import session_store
from routes import account, admin, billing, files, invoices, reports, webhooks

app = Flask(__name__)

for module in (account, billing, files, invoices, reports, webhooks):
    app.register_blueprint(module.bp)
app.register_blueprint(admin.bp)
app.register_blueprint(admin.api)


@app.before_request
def load_prefs():
    g.prefs = session_store.load(request.cookies.get(session_store.COOKIE_NAME, ""))


@app.after_request
def security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Content-Security-Policy"] = "default-src 'self'"
    return resp


@app.post("/prefs")
def save_prefs():
    prefs = {k: v for k, v in (request.get_json(force=True) or {}).items() if k in ("theme", "density", "timezone")}
    resp = app.make_response(("", 204))
    resp.set_cookie(session_store.COOKIE_NAME, session_store.dump(prefs), httponly=True, secure=True, samesite="Lax")
    return resp


if __name__ == "__main__":
    app.run()
