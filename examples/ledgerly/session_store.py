import base64
import hashlib
import hmac
import pickle

import config

COOKIE_NAME = "ledgerly_prefs"


def _sign(data: bytes) -> str:
    return hmac.new(config.SESSION_SECRET.encode(), data, hashlib.sha256).hexdigest()


def dump(prefs: dict) -> str:
    data = pickle.dumps(prefs)
    return base64.urlsafe_b64encode(data).decode() + "." + _sign(data)


def load(cookie: str) -> dict:
    try:
        encoded, sig = cookie.rsplit(".", 1)
        data = base64.urlsafe_b64decode(encoded.encode())
    except ValueError:
        return {}
    if not hmac.compare_digest(sig, _sign(data)):
        return {}
    return pickle.loads(data)
