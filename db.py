import sqlite3
from typing import Generator

DB_PATH = "app.db"


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")  # allows concurrent reads + writes
    conn.execute("PRAGMA busy_timeout=30000")  # wait up to 30s instead of failing
    return conn


def init_db():
    db = get_db()

    # User table
    db.execute("""
        CREATE TABLE IF NOT EXISTS user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    # CSV table
    db.execute("""
        CREATE TABLE IF NOT EXISTS csv (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            current_index INTEGER DEFAULT -1,
            filename TEXT,
            FOREIGN KEY(user_id) REFERENCES user(id)
        )
    """)

    # Data table
    db.execute("""
        CREATE TABLE IF NOT EXISTS data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            csv_id INTEGER,
            sno INTEGER,
            type_id INTEGER,
            domain_id INTEGER,
            language_id INTEGER,
            sourcetext TEXT,
            giventranslation TEXT,
            FOREIGN KEY(csv_id) REFERENCES csv(id)
        )
    """)

    # Model table
    db.execute("""
        CREATE TABLE IF NOT EXISTS model (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT
        )
    """)

    # Model translation table
    db.execute("""
        CREATE TABLE IF NOT EXISTS model_translation (
            model_id INTEGER,
            row_id INTEGER,
            translation TEXT,
            PRIMARY KEY (model_id, row_id),
            FOREIGN KEY(model_id) REFERENCES model(id),
            FOREIGN KEY(row_id) REFERENCES data(id)
        )
    """)

    # Result table
    db.execute("""
        CREATE TABLE IF NOT EXISTS result (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            row_id INTEGER UNIQUE,
            similarity REAL,
            result TEXT,
            FOREIGN KEY(row_id) REFERENCES data(id)
        )
    """)

    # Type table
    db.execute("""
        CREATE TABLE IF NOT EXISTS type (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT
        )
    """)

    # Domain table
    db.execute("""
        CREATE TABLE IF NOT EXISTS domain (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT
        )
    """)

    # Language table
    db.execute("""
        CREATE TABLE IF NOT EXISTS language (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT
        )
    """)

    db.commit()
    db.close()