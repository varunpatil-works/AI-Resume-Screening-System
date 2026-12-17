import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone

# Store the database beside this Python file
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "candidate_memory.db"


def init_database():
    """Create the candidate memory database."""

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                filename TEXT,
                skills TEXT,
                experience TEXT,
                score REAL,
                job_description TEXT,
                report TEXT,
                created_at TEXT
            )
        """)


def save_candidate(candidate):
    """Save an analyzed candidate permanently."""

    init_database()

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO candidates (
                name,
                filename,
                skills,
                experience,
                score,
                job_description,
                report,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            candidate.get("name", "Unknown"),
            candidate.get("filename", ""),
            json.dumps(candidate.get("skills", [])),
            candidate.get("experience", ""),
            candidate.get("score"),
            candidate.get("job_description", ""),
            candidate.get("report", ""),
            datetime.now(timezone.utc).isoformat()
        ))


def get_all_candidates():
    """Retrieve previously analyzed candidates."""

    init_database()

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT *
            FROM candidates
            ORDER BY created_at DESC
        """).fetchall()

        return [dict(row) for row in rows]


def search_candidates(keyword):
    """Search saved candidates by name or skills."""

    candidates = get_all_candidates()
    keyword = keyword.lower().strip()

    return [
        candidate
        for candidate in candidates
        if keyword in candidate["name"].lower()
        or keyword in candidate["skills"].lower()
    ]


def delete_candidate(candidate_id):
    """Delete a candidate using its database ID."""

    init_database()

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "DELETE FROM candidates WHERE id = ?",
            (candidate_id,)
        )


if __name__ == "__main__":
    init_database()
    print("Candidate Memory Database initialized successfully!")