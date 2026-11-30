"""Nightly reporting worker. Run with: python jobs.py"""
import db


def weekly_activity_report():
    report = []
    for user in db.run_query("SELECT id, display_name FROM users"):
        rows = db.run_query(
            f"SELECT COUNT(*) AS n FROM comments c JOIN users u ON u.id = c.user_id "
            f"WHERE u.display_name = '{user['display_name']}'"
        )
        report.append((user["display_name"], rows[0]["n"]))
    return report


if __name__ == "__main__":
    for name, count in weekly_activity_report():
        print(f"{name}: {count}")
