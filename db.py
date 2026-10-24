import sqlite3
import os
from typing import Optional
from flask import g, current_app

DATABASE = os.path.join(os.path.dirname(__file__), 'notes.db')

def get_db() -> sqlite3.Connection:
    """Retrieve or create an active SQLite database connection for the current context."""
    if 'db' not in g:
        try:
            db_path = current_app.config.get('DATABASE', DATABASE)
        except RuntimeError:
            db_path = DATABASE
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(e: Optional[BaseException] = None) -> None:
    """Close the current request database connection if open."""
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db(db_path: Optional[str] = None) -> None:
    """Initialize database tables using schema.sql."""
    target_path = db_path or DATABASE
    conn = sqlite3.connect(target_path)
    schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
    with open(schema_path, 'r', encoding='utf-8') as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Initialized notes.db successfully.")
