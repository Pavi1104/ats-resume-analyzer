import sqlite3
import logging
from datetime import datetime, timedelta, timezone

DB_NAME = "ats_scans.db"
logger = logging.getLogger(__name__)


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # Lets us read rows like Python dictionaries
    return conn


def init_db():
    """Creates the scans table if it does not already exist."""
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            ats_score REAL NOT NULL,
            matched_skills TEXT,
            missing_skills TEXT,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()
    logger.info("SQLite database initialized.")


def save_scan(role: str, ats_score: float, matched: list, missing: list) -> int:
    """Inserts one scan result into SQLite and returns its new row ID."""
    conn = get_connection()
    cursor = conn.execute(
        """
        INSERT INTO scans (role, ats_score, matched_skills, missing_skills, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            role,
            ats_score,
            ", ".join(matched),
            ", ".join(missing),
            datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d %H:%M"),
        ),
    )
    conn.commit()
    scan_id = cursor.lastrowid
    conn.close()
    return scan_id


def get_history():
    """Fetches the 10 most recent scans."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM scans ORDER BY id DESC LIMIT 10").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_analytics():
    """Returns total scans, best-fit role, and recent scan history."""
    conn = get_connection()
    total = conn.execute("SELECT COUNT(*) AS c FROM scans").fetchone()["c"]
    best = conn.execute(
        "SELECT role, ats_score FROM scans ORDER BY ats_score DESC LIMIT 1"
    ).fetchone()
    recent = conn.execute(
        "SELECT role, ats_score, missing_skills, created_at FROM scans ORDER BY id DESC LIMIT 5"
    ).fetchall()
    conn.close()

    return {
        "total_scans": total or 0,
        "best_role": f"{best['role']} ({best['ats_score']}%)" if best else "None yet",
        "recent_scans": [dict(r) for r in recent],
    }