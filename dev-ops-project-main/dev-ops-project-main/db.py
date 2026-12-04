import sqlite3

DATABASE = "urls.db"

def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    with get_db() as connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS urls (short_url TEXT PRIMARY KEY, long_url TEXT NOT NULL, hits INTEGER NOT NULL DEFAULT 0)""")
