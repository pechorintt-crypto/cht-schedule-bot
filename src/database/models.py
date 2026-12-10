"""Схемы таблиц базы данных."""

USERS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    first_name TEXT,
    last_name TEXT,
    group_name TEXT,
    notify_enabled INTEGER DEFAULT 0,
    notify_time TEXT DEFAULT '08:00',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""

PDF_META_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS pdf_meta (
    day INTEGER PRIMARY KEY,
    url TEXT NOT NULL,
    file_hash TEXT,
    downloaded_at TEXT
);
"""

SCHEDULE_CACHE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS schedule_cache (
    cache_key TEXT PRIMARY KEY,
    data TEXT NOT NULL,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""