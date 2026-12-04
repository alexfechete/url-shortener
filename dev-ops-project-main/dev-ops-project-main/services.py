import sqlite3
from contextlib import closing
from random import choices
from string import ascii_letters, digits
from urllib.parse import urlparse

from db import get_db

# Every fixed top-level path, because /<short_url> would otherwise collide
RESERVED_CODES = {"api", "health", "urls", "stats", "static"}

#validation

def is_valid_url(url):
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def is_valid_code(code):
    return (
        code.isascii()
        and code.isalnum()
        and len(code) <= 32
        and code.lower() not in RESERVED_CODES
    )


def clamp_paging(limit, offset):
    return max(1, min(limit, 100)), max(0, offset)


#small DB helpers

def _fetch_one(query, params=()):
    with closing(get_db()) as connection:
        return connection.execute(query, params).fetchone()


def _fetch_all(query, params=()):
    with closing(get_db()) as connection:
        return connection.execute(query, params).fetchall()


def _write(query, params=()):
    """Run a write query and return the number of affected rows."""
    with closing(get_db()) as connection:
        cursor = connection.execute(query, params)
        connection.commit()
        return cursor.rowcount


#create

def shorten_url(long_url):
    while True:
        code = "".join(choices(ascii_letters + digits, k=8))
        try:
            _write("INSERT INTO urls (short_url, long_url) VALUES (?, ?)", (code, long_url))
            return code
        except sqlite3.IntegrityError:
            pass


def shorten_url_custom(long_url, code):
    try:
        _write("INSERT INTO urls (short_url, long_url) VALUES (?, ?)", (code, long_url))
        return True
    except sqlite3.IntegrityError:
        return False


#read

def resolve_url(value):
    code = urlparse(value).path.strip("/").split("/")[-1]
    if not code:
        return None
    row = _fetch_one("SELECT long_url FROM urls WHERE short_url = ?", (code,))
    return row["long_url"] if row else None


def get_url(code):
    row = _fetch_one("SELECT short_url, long_url, hits FROM urls WHERE short_url = ?", (code,))
    return dict(row) if row else None


def list_urls(limit=20, offset=0):
    limit, offset = clamp_paging(limit, offset)
    rows = _fetch_all(
        "SELECT short_url, long_url, hits FROM urls ORDER BY rowid DESC LIMIT ? OFFSET ?",
        (limit, offset),
    )
    return [dict(r) for r in rows]


def get_stats():
    row = _fetch_one(
        "SELECT COUNT(*) AS total_urls, COALESCE(SUM(hits), 0) AS total_hits FROM urls"
    )
    return dict(row)


#updates / deletes

def update_url(code, long_url):
    return _write("UPDATE urls SET long_url = ? WHERE short_url = ?", (long_url, code)) > 0


def delete_url(code):
    return _write("DELETE FROM urls WHERE short_url = ?", (code,)) > 0


def record_hit(code):
    """Return the long URL and count the hit, or None if the code doesn't exist."""
    with closing(get_db()) as connection:
        row = connection.execute(
            "SELECT long_url FROM urls WHERE short_url = ?", (code,)
        ).fetchone()
        if row is None:
            return None
        connection.execute("UPDATE urls SET hits = hits + 1 WHERE short_url = ?", (code,))
        connection.commit()
        return row["long_url"]
