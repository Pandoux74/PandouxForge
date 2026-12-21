import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "arenaforge.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"
SCORING_SCHEMA_PATH = BASE_DIR / "scoring_schema.sql"


def connect_db():

    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def init_db():

    connection = connect_db()

    try:
        schema = SCHEMA_PATH.read_text(encoding="utf-8")

        scoring_schema = SCORING_SCHEMA_PATH.read_text(
            encoding="utf-8"
        )

        connection.executescript(
            "BEGIN;\n"
            + schema
            + "\n"
            + scoring_schema
            + "\nCOMMIT;"
        )

        print("ArenaForge database initialized successfully.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    init_db()