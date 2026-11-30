"""Background worker: delivers queued events to tenant webhooks."""
import json
import time

import requests

import db


def deliver_pending(batch=50):
    events = db.query(
        "SELECT e.id, e.payload, w.url FROM webhook_events e JOIN webhooks w ON w.id = e.webhook_id "
        "WHERE e.delivered_at IS NULL AND w.active = 1 ORDER BY e.id LIMIT ?",
        (batch,),
    )
    for ev in events:
        try:
            resp = requests.post(ev["url"], json=json.loads(ev["payload"]), timeout=10)
            status = resp.status_code
            body = resp.text[:2000]
        except requests.RequestException as exc:
            status, body = 0, str(exc)[:2000]
        db.execute(
            "UPDATE webhook_events SET delivered_at = ?, response_status = ?, response_body = ? WHERE id = ?",
            (int(time.time()), status, body, ev["id"]),
        )


if __name__ == "__main__":
    while True:
        deliver_pending()
        time.sleep(5)
