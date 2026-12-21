import sys
import time 
import sqlite3

import requests

API_URL = "https://openlibrary.org/search.json"
FIELDS = "key,title,author_name,first_publish_year"

SCHEMA="""
CREATE TABLE IF NOT EXISTS authors (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS books (
    id                 INTEGER PRIMARY KEY,
    ol_key             TEXT NOT NULL UNIQUE,
    title              TEXT NOT NULL,
    first_publish_year INTEGER CHECK (first_publish_year BETWEEN 0 AND 2100)
);
CREATE TABLE IF NOT EXISTS book_authors (
    book_id   INTEGER NOT NULL REFERENCES books(id) ON DELETE CASCADE,
    author_id INTEGER NOT NULL REFERENCES authors(id) ON DELETE CASCADE,
    PRIMARY KEY (book_id, author_id)
);
"""

def fetch_books(query, limit=20):
    params = {"q": query, "fields": FIELDS, "limit": limit}
    headers = {"User-Agent": "Omkar"}
    for attempt in range(2):
        resp = requests.get(API_URL, params=params, headers=headers, timeout=10)
        if(resp.status_code == 429 or resp.status_code >= 500) and attempt == 0:
            time.sleep(2)
            continue
        resp.raise_for_status()
        return resp.json().get("docs", [])
    return []

def init_db(path):
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn


def save_books(conn, docs):
    saved = 0
    with conn:
        for doc in docs:
            key, title = doc.get("key"), doc.get("title")
            if not key or not title:
                continue
            year = doc.get("first_publish_year")
            book_id = conn.execute(
                """INSERT INTO books (ol_key, title, first_publish_year)
                   VALUES (?, ?, ?)
                   ON CONFLICT(ol_key) DO UPDATE SET
                       title = excluded.title,
                       first_publish_year = excluded.first_publish_year
                   RETURNING id""",
                (key, title, year),
            ).fetchone()[0]
            for name in doc.get("author_name", []):
                conn.execute("INSERT OR IGNORE INTO authors (name) VALUES (?)", (name,))
                author_id = conn.execute(
                    "SELECT id FROM authors WHERE name = ?", (name,)
                ).fetchone()[0]
                conn.execute(
                    "INSERT OR IGNORE INTO book_authors (book_id, author_id) VALUES (?, ?)",
                    (book_id, author_id),
                )
            saved += 1
    return saved


def show_books(conn):
    rows = conn.execute(
        """SELECT b.title, b.first_publish_year, GROUP_CONCAT(a.name, ', ')
           FROM books b
           LEFT JOIN book_authors ba ON ba.book_id = b.id
           LEFT JOIN authors a ON a.id = ba.author_id
           GROUP BY b.id
           ORDER BY b.first_publish_year"""
    ).fetchall()
    print(f"{'Year':<6} {'Title':<50} Authors")
    for title, year, authors in rows:
        print(f"{year or '?':<6} {title[:50]:<50} {authors or ''}")


if __name__ == "__main__":
    query = sys.argv[1] if len(sys.argv) > 1 else "network security"
    conn = init_db("books.db")
    print("SQLite version:", sqlite3.sqlite_version)
    print("Saved", save_books(conn, fetch_books(query)), "books")
    print("Books in DB:", conn.execute("SELECT COUNT(*) FROM books").fetchone()[0])
    show_books(conn)
