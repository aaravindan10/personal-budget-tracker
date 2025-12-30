import sqlite3
from pathlib import Path
from datetime import date

DB_FILE = Path(__file__).with_name("budget.db")

def _get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    with _get_conn() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS transactions(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT CHECK(type IN ('income','expense')) NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                date TEXT NOT NULL
            );"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS settings(
                key TEXT PRIMARY KEY,
                value TEXT
            );"""
        )
        cur = conn.execute("SELECT value FROM settings WHERE key='daily_limit'")
        row = cur.fetchone()
        if row is None:
            conn.execute("INSERT INTO settings(key,value) VALUES('daily_limit', ?)", ("1000",))
        conn.commit()

def add_transaction(t_type: str, category: str, amount: float, description: str, date_str: str | None = None):
    if date_str is None or not date_str.strip():
        date_str = date.today().isoformat()
    with _get_conn() as conn:
        conn.execute(
            """INSERT INTO transactions(type, category, amount, description, date)
                   VALUES (?,?,?,?,?)""", (t_type, category, amount, description, date_str)
        )
        conn.commit()

def fetch_transactions(month: int | None = None, year: int | None = None):
    query = "SELECT id, type, category, amount, description, date FROM transactions"
    params: tuple = ()
    if month and year:
        query += " WHERE strftime('%m', date) = ? AND strftime('%Y', date) = ?"
        params = (f"{month:02d}", str(year))
    query += " ORDER BY date DESC, id DESC"
    with _get_conn() as conn:
        cur = conn.cursor()
        cur.execute(query, params)
        return cur.fetchall()

def totals():
    with _get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT SUM(amount) FROM transactions WHERE type='income'")
        income = cur.fetchone()[0] or 0.0
        cur.execute("SELECT SUM(amount) FROM transactions WHERE type='expense'")
        expense = cur.fetchone()[0] or 0.0
        return float(income), float(expense), float(income - expense)

def get_today_expense():
    with _get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            """SELECT SUM(amount) FROM transactions
                   WHERE type='expense' AND date = date('now','localtime')"""
        )
        result = cur.fetchone()[0]
        return float(result or 0.0)

def get_no_spend_streak(max_days: int = 60):
    with _get_conn() as conn:
        cur = conn.cursor()
        streak = 0
        for i in range(1, max_days + 1):
            cur.execute(
                "SELECT COUNT(*) FROM transactions WHERE type='expense' AND date = date('now','localtime','-{} day')".format(i)
            )
            if cur.fetchone()[0] == 0:
                streak += 1
            else:
                break
        return streak

def get_setting(key: str, default: str | None = None) -> str | None:
    with _get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT value FROM settings WHERE key=?", (key,))
        row = cur.fetchone()
        return row[0] if row else default

def set_setting(key: str, value: str):
    with _get_conn() as conn:
        conn.execute("""INSERT INTO settings(key,value) VALUES(?,?)
                        ON CONFLICT(key) DO UPDATE SET value=excluded.value""", (key, value))
        conn.commit()
