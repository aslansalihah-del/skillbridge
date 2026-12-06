"""
db.py
------
Database layer. Works with TWO databases using the same code:
  * PostgreSQL (Supabase) when the DATABASE_URL environment variable is set  -> used online
  * SQLite (a local file skillbridge.db) when it is not set                   -> used for local testing
All SQL in the app is written with "?" placeholders; for PostgreSQL they are
converted to "%s" automatically.
"""
import os
import sqlite3
from datetime import datetime, timezone

from flask import g

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
IS_POSTGRES = DATABASE_URL.startswith("postgres")
SQLITE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "skillbridge.db")

if IS_POSTGRES:
    import psycopg2
    import psycopg2.extras


def now():
    """Current UTC time as text, e.g. 2026-12-06T10:30:00"""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")


def _connect():
    if IS_POSTGRES:
        return psycopg2.connect(DATABASE_URL, cursor_factory=psycopg2.extras.RealDictCursor)
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_db():
    """One connection per web request (stored on flask.g)."""
    if "db" not in g:
        g.db = _connect()
    return g.db


def close_db(_exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def query(sql, params=(), one=False, commit=False):
    """Run SQL and return rows as dicts.
    one=True    -> return the first row (or None)
    commit=True -> save changes (INSERT / UPDATE / DELETE)"""
    conn = get_db()
    if IS_POSTGRES:
        sql = sql.replace("?", "%s")
    cur = conn.cursor()
    try:
        cur.execute(sql, params)
        rows = []
        if cur.description:  # the statement returned rows (SELECT or ... RETURNING)
            rows = [dict(r) for r in cur.fetchall()]
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
    if one:
        return rows[0] if rows else None
    return rows


# ---------------------------------------------------------------------------
# Tables (same structure on SQLite and PostgreSQL; only the ID type differs)
# ---------------------------------------------------------------------------
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id {ID},
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user',
    phone TEXT DEFAULT '',
    skills TEXT DEFAULT '',
    is_blocked INTEGER DEFAULT 0,
    resume_decision TEXT DEFAULT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS resumes (
    id {ID},
    user_id INTEGER NOT NULL,
    file_name TEXT,
    raw_text TEXT,
    parsed_json TEXT,
    skills TEXT,
    uploaded_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS jobs (
    id {ID},
    title TEXT NOT NULL,
    company TEXT NOT NULL,
    location TEXT,
    job_type TEXT,
    salary TEXT,
    skills TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS liked_jobs (
    id {ID},
    user_id INTEGER NOT NULL,
    job_id INTEGER NOT NULL,
    liked_at TEXT NOT NULL,
    UNIQUE (user_id, job_id)
);
CREATE TABLE IF NOT EXISTS target_jobs (
    id {ID},
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    required_skills TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS skill_tracker (
    id {ID},
    user_id INTEGER NOT NULL,
    skill TEXT NOT NULL,
    source TEXT,
    status TEXT NOT NULL DEFAULT 'to_learn',
    added_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE (user_id, skill)
);
CREATE TABLE IF NOT EXISTS password_resets (
    id {ID},
    user_id INTEGER NOT NULL,
    token_hash TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    used INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS tickets (
    id {ID},
    user_id INTEGER NOT NULL,
    subject TEXT NOT NULL,
    message TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    admin_reply TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS faqs (
    id {ID},
    keywords TEXT NOT NULL,
    question TEXT NOT NULL,
    answer TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT
);
CREATE TABLE IF NOT EXISTS activity (
    id {ID},
    user_id INTEGER,
    action TEXT NOT NULL,
    details TEXT DEFAULT '',
    created_at TEXT NOT NULL
);
"""


def schema_sql(postgres=IS_POSTGRES):
    id_type = "SERIAL PRIMARY KEY" if postgres else "INTEGER PRIMARY KEY AUTOINCREMENT"
    return SCHEMA.replace("{ID}", id_type)


def init_db():
    """Create tables and add sample data the first time the server starts."""
    from seed_data import JOBS, FAQS, DEFAULT_SETTINGS

    conn = get_db()
    cur = conn.cursor()
    for statement in schema_sql().split(";"):
        if statement.strip():
            cur.execute(statement)
    conn.commit()
    cur.close()

    if query("SELECT COUNT(*) AS n FROM jobs", one=True)["n"] == 0:
        for j in JOBS:
            query("INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) "
                  "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                  (j["title"], j["company"], j["location"], j["job_type"], j["salary"],
                   ", ".join(j["skills"]), j["description"], now()), commit=True)

    if query("SELECT COUNT(*) AS n FROM faqs", one=True)["n"] == 0:
        for f in FAQS:
            query("INSERT INTO faqs (keywords, question, answer) VALUES (?, ?, ?)",
                  (f["keywords"], f["question"], f["answer"]), commit=True)

    for key, value in DEFAULT_SETTINGS.items():
        if not query("SELECT key FROM settings WHERE key = ?", (key,), one=True):
            query("INSERT INTO settings (key, value) VALUES (?, ?)", (key, value), commit=True)
