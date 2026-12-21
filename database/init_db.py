import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "arenaforge.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"


def init_db():
    connection = sqlite3.connect(DB_PATH)

    try:
        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        connection.executescript(schema)
        connection.commit()

        print("ArenaForge database initialized successfully.")

    finally:
        connection.close()


if __name__ == "__main__":
    init_db()