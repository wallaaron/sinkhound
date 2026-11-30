import os

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
DEBUG = os.getenv("APP_DEBUG", "true").lower() == "true"
DATABASE_PATH = os.getenv("DATABASE_PATH", "app.db")
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "/srv/uploads")
BLOCKED_HOSTS = {"localhost", "127.0.0.1"}
ALLOWED_REDIRECTS = {"/dashboard", "/settings", "/billing"}
