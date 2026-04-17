import sqlite3
import os

DB_NAME = os.path.join("data", "database.db")


def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT,
        name TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS partners (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        description TEXT,
        date TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS entry_lines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        entry_id INTEGER,
        account_id INTEGER,
        debit REAL,
        credit REAL,
        partner_id INTEGER
    )
    """)

    # міграція якщо база вже існує без date
    cur.execute("PRAGMA table_info(entries)")
    columns = [col[1] for col in cur.fetchall()]
    if "date" not in columns:
        cur.execute("ALTER TABLE entries ADD COLUMN date TEXT")

    conn.commit()
    conn.close()