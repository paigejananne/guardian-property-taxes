import json
import sqlite3
import config


def _conn():
    conn = sqlite3.connect(config.CACHE_DB)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS lookups (k TEXT PRIMARY KEY, v TEXT)"
    )
    return conn


def get_cached(key):
    with _conn() as conn:
        row = conn.execute("SELECT v FROM lookups WHERE k=?", (key,)).fetchone()
    return (True, json.loads(row[0])) if row else (False, None)


def save_cached(key, value):
    with _conn() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO lookups VALUES (?, ?)",
            (key, json.dumps(value)),
        )