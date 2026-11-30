"""Nightly export job: writes saved reports and expense sheets to CSV for each tenant."""
import csv
import io
import json
import os

import config
import db


def export_saved_report(report_id):
    row = db.one("SELECT tenant_id, name, config FROM saved_reports WHERE id = ?", (report_id,))
    cfg = json.loads(row["config"])
    rows = db.query(
        f"SELECT id, customer_name, total_cents, issued_on FROM invoices "
        f"WHERE tenant_id = ? AND status = ? ORDER BY {cfg['sort']}",
        (row["tenant_id"], cfg.get("status", "sent")),
    )
    return _to_csv(["id", "customer_name", "total_cents", "issued_on"], rows)


def export_expenses(tenant_id, month):
    rows = db.query(
        "SELECT spent_on, merchant, category, amount_cents, memo FROM expenses "
        "WHERE tenant_id = ? AND strftime('%Y-%m', spent_on) = ? ORDER BY spent_on",
        (tenant_id, month),
    )
    return _to_csv(["spent_on", "merchant", "category", "amount_cents", "memo"], rows)


def _to_csv(headers, rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=headers)
    writer.writeheader()
    for r in rows:
        writer.writerow({h: r[h] for h in headers})
    return buf.getvalue()


def run_nightly():
    out_dir = os.path.join(config.UPLOAD_ROOT, "exports")
    os.makedirs(out_dir, exist_ok=True)
    for rep in db.query("SELECT id, tenant_id FROM saved_reports"):
        with open(os.path.join(out_dir, f"{rep['tenant_id']}-report-{rep['id']}.csv"), "w") as fh:
            fh.write(export_saved_report(rep["id"]))


if __name__ == "__main__":
    run_nightly()
