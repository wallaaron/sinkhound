import sqlite3
from contextlib import contextmanager

import config


@contextmanager
def connect():
    conn = sqlite3.connect(config.DATABASE_URL, isolation_level=None)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def query(sql, params=()):
    with connect() as conn:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]


def one(sql, params=()):
    rows = query(sql, params)
    return rows[0] if rows else None


def execute(sql, params=()):
    with connect() as conn:
        cur = conn.execute(sql, params)
        return cur.lastrowid


SORTABLE_COLUMNS = {
    "date": "issued_on",
    "amount": "total_cents",
    "customer": "customer_name",
    "status": "status",
}


def list_invoices(tenant_id, sort="date", direction="desc"):
    column = SORTABLE_COLUMNS.get(sort, "issued_on")
    order = "DESC" if direction == "desc" else "ASC"
    return query(
        f"SELECT id, customer_name, total_cents, status, issued_on FROM invoices "
        f"WHERE tenant_id = ? ORDER BY {column} {order}",
        (tenant_id,),
    )
