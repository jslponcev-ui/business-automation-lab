"""Offline business intake workflow; synthetic data only."""
import json
import re
import sqlite3
import sys

def init(db):
    db.execute("CREATE TABLE IF NOT EXISTS intake (id TEXT PRIMARY KEY, email TEXT NOT NULL, category TEXT NOT NULL)")
    db.commit()

def process(db, events):
    init(db)
    result = {"accepted": [], "duplicate": [], "rejected": []}
    for index, event in enumerate(events):
        if not isinstance(event, dict):
            result["rejected"].append({"row": index, "reason": "invalid record"})
            continue
        key = event.get("id")
        email = event.get("email")
        category = event.get("category")
        if not isinstance(key, str) or not key.strip() or not isinstance(email, str) or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email.strip()) or category not in ("sales", "support", "billing"):
            result["rejected"].append({"row": index, "reason": "invalid id, email or category"})
            continue
        with db:
            existing = db.execute("SELECT email, category FROM intake WHERE id=?", (key.strip(),)).fetchone()
            values = (email.strip().lower(), category)
            if existing is not None:
                if existing == values:
                    result["duplicate"].append(key.strip())
                else:
                    result["rejected"].append({"row": index, "reason": "id collision"})
                continue
            db.execute("INSERT INTO intake VALUES (?, ?, ?)", (key.strip(), *values))
        result["accepted"].append({"id": key.strip(), "queue": category, "status": "pending_review"})
    return result

SAMPLE = [{"id":"A1","email":"demo@example.com","category":"sales"},{"id":"A1","email":"demo@example.com","category":"sales"},{"id":"A2","email":"invalid","category":"billing"}]

if __name__ == "__main__":
    events = json.load(open(sys.argv[1], encoding="utf-8")) if len(sys.argv)>1 else SAMPLE
    with sqlite3.connect(sys.argv[2] if len(sys.argv)>2 else ":memory:") as db:
        print(json.dumps(process(db, events), indent=2))
