import csv
import re
import sqlite3
import sys

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id    INTEGER PRIMARY KEY,
    name  TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);
"""


def read_users(path):
    valid, rejected = [], []
    with open(path, newline="", encoding="utf-8") as f:
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip().lower()
            if name and EMAIL_RE.match(email):
                valid.append((name, email))
            else:
                rejected.append((line_no, row))
    return valid, rejected


def save_users(conn, users):
    before = conn.total_changes
    with conn:
        conn.executemany(
            "INSERT INTO users (name, email) VALUES (?, ?) ON CONFLICT(email) DO NOTHING",
            users,
        )
    return conn.total_changes - before


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "users.csv"
    conn = sqlite3.connect("users.db")
    conn.executescript(SCHEMA)
    valid, rejected = read_users(path)
    for line_no, row in rejected:
        print(f"Skipped line {line_no}: {row}")
    added = save_users(conn, valid)
    print(f"Added {added} new users, {len(valid) - added} already existed")
    for name, email in conn.execute("SELECT name, email FROM users ORDER BY name"):
        print(f"{name:<20} {email}")