# AccuKnox AI Security Engineer Trainee: Assignment 1

Three small Python scripts using SQLite.

## Setup
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

## 1. Books API to SQLite (books/fetch_books.py)
Fetches books from the Open Library search API, stores them in three linked
tables (books, authors, book_authors) and prints them with a JOIN.
Run: python books/fetch_books.py "network security"

## 2. Student scores and bar chart (scores/fetch_scores.py)
Serves scores.json as a mock API, skips invalid records, prints the average
and saves scores_chart.png.
Run: in scores/, start `python -m http.server 8000`, then `python fetch_scores.py`

## 3. CSV to SQLite (csv_import/import_users.py)
Reads users.csv, checks names and emails, and inserts new users only.
Run: in csv_import/, `python import_users.py`

## Design choices
- Parameterized SQL everywhere, so input can't become SQL commands.
- Upserts and UNIQUE keys, so rerunning a script never adds duplicates.
- One transaction per batch, so a failure saves nothing half-done.
- Input is checked before saving, and HTTP calls have timeouts.