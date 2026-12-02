import sqlite3
import hashlib
import json

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def get_connection():
    conn = sqlite3.connect(
        "careerlens.db",
        timeout=10
    )

    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 5000")

    return conn


@contextmanager
def database_connection():
    """
    Safely manage database connections.
    Automatically commits successful operations,
    rolls back failed operations and closes connections.
    """

    conn = get_connection()

    try:
        yield conn
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# --------------------------------------------------
# DATABASE MIGRATION
# --------------------------------------------------

def ensure_analysis_schema(conn):
    """
    Safely add new columns to an existing database.
    Existing records remain unchanged.
    """

    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(analysis_history)")

    columns = [
        column["name"]
        for column in cursor.fetchall()
    ]

    if "semantic_matches" not in columns:
        cursor.execute("""
            ALTER TABLE analysis_history
            ADD COLUMN semantic_matches TEXT
        """)

    conn.commit()


# --------------------------------------------------
# CREATE TABLES
# --------------------------------------------------

def create_tables():

    with database_connection() as conn:

        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                file_data BLOB NOT NULL,
                resume_text TEXT,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS job_descriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                job_title TEXT NOT NULL,
                company_name TEXT,
                description TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                resume_id INTEGER NOT NULL,
                job_id INTEGER NOT NULL,
                match_score REAL,
                matching_skills TEXT,
                missing_skills TEXT,
                semantic_matches TEXT,
                analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (resume_id) REFERENCES resumes(id),
                FOREIGN KEY (job_id) REFERENCES job_descriptions(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_sessions (
                token_hash TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                expires_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        # Safely migrate existing databases
        ensure_analysis_schema(conn)

        # Performance indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_resumes_user_id
            ON resumes(user_id, id DESC)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_jobs_user_id
            ON job_descriptions(user_id, id DESC)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_analysis_user_id
            ON analysis_history(user_id, id DESC)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_sessions_user_id
            ON user_sessions(user_id)
        """)


# --------------------------------------------------
# RESUME OPERATIONS
# --------------------------------------------------

def save_resume(user_id, file_name, file_data):

    with database_connection() as conn:

        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO resumes (
                user_id,
                file_name,
                file_data
            )
            VALUES (?, ?, ?)
        """, (user_id, file_name, file_data))

        resume_id = cursor.lastrowid

    return resume_id


def get_latest_resume(user_id):

    with database_connection() as conn:

        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, file_name, file_data, uploaded_at
            FROM resumes
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 1
        """, (user_id,))

        resume = cursor.fetchone()

    return resume


# --------------------------------------------------
# JOB DESCRIPTION OPERATIONS
# --------------------------------------------------

def save_job_description(
    user_id,
    job_title,
    company_name,
    description
):

    with database_connection() as conn:

        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO job_descriptions (
                user_id,
                job_title,
                company_name,
                description
            )
            VALUES (?, ?, ?, ?)
        """, (
            user_id,
            job_title,
            company_name,
            description
        ))

        job_id = cursor.lastrowid

    return job_id


def get_latest_job_description(user_id):

    with database_connection() as conn:

        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                id,
                job_title,
                company_name,
                description,
                created_at
            FROM job_descriptions
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 1
        """, (user_id,))

        job = cursor.fetchone()

    return job


# --------------------------------------------------
# ANALYSIS OPERATIONS
# --------------------------------------------------

def save_analysis(
    user_id,
    resume_id,
    job_id,
    match_score,
    matching_skills,
    missing_skills,
    semantic_matches=None
):

    semantic_data = json.dumps(
        semantic_matches or []
    )

    with database_connection() as conn:

        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO analysis_history (
                user_id,
                resume_id,
                job_id,
                match_score,
                matching_skills,
                missing_skills,
                semantic_matches
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            resume_id,
            job_id,
            match_score,
            ", ".join(matching_skills),
            ", ".join(missing_skills),
            semantic_data
        ))

        analysis_id = cursor.lastrowid

    return analysis_id


def get_latest_analysis(user_id):

    with database_connection() as conn:

        # Ensure compatibility with older databases
        ensure_analysis_schema(conn)

        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                analysis_history.*,
                job_descriptions.job_title,
                job_descriptions.company_name

            FROM analysis_history

            LEFT JOIN job_descriptions
                ON analysis_history.job_id = job_descriptions.id

            WHERE analysis_history.user_id = ?

            ORDER BY analysis_history.id DESC
            LIMIT 1
        """, (user_id,))

        result = cursor.fetchone()

    return result


# --------------------------------------------------
# USER SESSION OPERATIONS
# --------------------------------------------------

def create_user_session(user_id, token):

    token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()

    expires_at = (
        datetime.now(timezone.utc) + timedelta(days=30)
    ).isoformat()

    now = datetime.now(timezone.utc).isoformat()

    with database_connection() as conn:

        cursor = conn.cursor()

        # Remove expired sessions
        cursor.execute("""
            DELETE FROM user_sessions
            WHERE expires_at <= ?
        """, (now,))

        cursor.execute("""
            INSERT OR REPLACE INTO user_sessions (
                token_hash,
                user_id,
                expires_at
            )
            VALUES (?, ?, ?)
        """, (
            token_hash,
            user_id,
            expires_at
        ))


def get_user_by_session(token):

    token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()

    now = datetime.now(timezone.utc).isoformat()

    with database_connection() as conn:

        cursor = conn.cursor()

        cursor.execute("""
            SELECT users.*
            FROM user_sessions

            JOIN users
                ON users.id = user_sessions.user_id

            WHERE user_sessions.token_hash = ?
            AND user_sessions.expires_at > ?
        """, (
            token_hash,
            now
        ))

        user = cursor.fetchone()

    return user


def delete_user_session(token):

    token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()

    with database_connection() as conn:

        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM user_sessions
            WHERE token_hash = ?
        """, (token_hash,))


# --------------------------------------------------
# DIRECT EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    create_tables()

    print(
        "CareerLens database initialized successfully!"
    )
 