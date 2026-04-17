# =============================================================
#  config.py
#  Single source of truth for the DB connection.
#  Every other file does:  from config import get_connection
#  Nobody else reads .env directly.
# =============================================================

import os
import psycopg2
import psycopg2.extras          # gives us RealDictCursor (rows as dicts)
from dotenv import load_dotenv

load_dotenv()                   # reads .env from the project root


def get_connection():
    """
    Return a live psycopg2 connection to university_db.
    Uses individual env vars (DB_HOST, DB_PORT, etc.) so the
    connection string never has to be hardcoded anywhere.
    """
    return psycopg2.connect(
        host     = os.getenv("DB_HOST",     "localhost"),
        port     = int(os.getenv("DB_PORT", "5432")),
        dbname   = os.getenv("DB_NAME",     "university_db"),
        user     = os.getenv("DB_USER",     "postgres"),
        password = os.getenv("DB_PASSWORD", ""),
    )


def get_cursor(conn):
    """
    Return a RealDictCursor so every row comes back as a
    plain Python dict  e.g. {"student_id": 1, "first_name": "Aarav"}
    instead of a bare tuple.
    """
    return conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)


# =============================================================
#  Quick self-test — run directly to verify the connection:
#    python src/config.py
# =============================================================
if __name__ == "__main__":
    try:
        conn = get_connection()
        cur  = get_cursor(conn)
        cur.execute("SELECT current_database(), current_user, version();")
        row  = cur.fetchone()
        print("\n  Connection successful!")
        print(f"  Database : {row['current_database']}")
        print(f"  User     : {row['current_user']}")
        print(f"  Version  : {row['version'][:40]}...")
        conn.close()
    except Exception as e:
        print(f"\n  Connection FAILED: {e}")