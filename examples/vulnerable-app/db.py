import sqlite3

from config import DATABASE_PATH


def get_conn():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def run_query(sql, params=()):
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]


def search_products(term, sort="name"):
    clause = build_filter(term)
    return run_query(f"SELECT id, name, price FROM products WHERE {clause} ORDER BY name")


def build_filter(term):
    return "name LIKE '%" + term + "%'"


def get_user(user_id):
    rows = run_query(f"SELECT id, email, display_name, role FROM users WHERE id = {user_id}")
    return rows[0] if rows else None


def update_user(user_id, fields):
    cols = ", ".join(f"{k} = ?" for k in fields)
    with get_conn() as conn:
        conn.execute(f"UPDATE users SET {cols} WHERE id = ?", (*fields.values(), user_id))


def get_invoice(invoice_id):
    rows = run_query("SELECT * FROM invoices WHERE id = ?", (invoice_id,))
    return rows[0] if rows else None


def add_comment(user_id, body):
    with get_conn() as conn:
        conn.execute("INSERT INTO comments (user_id, body) VALUES (?, ?)", (user_id, body))


def list_comments():
    return run_query("SELECT c.id, c.body, u.display_name FROM comments c JOIN users u ON u.id = c.user_id")


def get_coupon(code):
    rows = run_query("SELECT * FROM coupons WHERE code = ?", (code,))
    return rows[0] if rows else None


def mark_coupon_used(code, user_id):
    with get_conn() as conn:
        conn.execute("UPDATE coupons SET used = 1 WHERE code = ?", (code,))
        conn.execute("UPDATE users SET credit = credit + 50 WHERE id = ?", (user_id,))
