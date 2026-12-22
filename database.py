import sqlite3
from contextlib import closing
from pathlib import Path


path = Path(__file__).with_name("progress.db")


def setup():
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY,
                date TEXT DEFAULT (datetime('now', 'localtime')),
                title TEXT,
                words INTEGER,
                seconds REAL,
                wpm INTEGER,
                score INTEGER,
                total INTEGER
            )
        """)


def save(title, words, seconds, wpm, score, total):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("""
            INSERT INTO sessions (title, words, seconds, wpm, score, total)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (title, words, seconds, wpm, score, total))


def load():
    with closing(sqlite3.connect(path)) as db:
        return db.execute("""
            SELECT date, title, words, seconds, wpm, score, total
            FROM sessions ORDER BY id DESC
        """).fetchall()
