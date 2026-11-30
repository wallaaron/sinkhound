import os

DATABASE_URL = os.environ.get("LEDGERLY_DB", "ledgerly.db")
JWT_KEYS_DIR = os.environ.get("LEDGERLY_JWT_KEYS", os.path.join(os.path.dirname(__file__), "keys"))
JWT_DEFAULT_KID = "2025-q4"
SESSION_SECRET = os.environ.get("LEDGERLY_SESSION_SECRET", "ledgerly-dev-session")
WEBHOOK_INBOUND_SECRET = os.environ["LEDGERLY_INBOUND_SECRET"]
UPLOAD_ROOT = os.environ.get("LEDGERLY_UPLOADS", "/var/lib/ledgerly/uploads")
REPORT_CACHE_TTL = 300
POST_LOGIN_TARGETS = {"/dashboard", "/invoices", "/reports", "/settings"}
