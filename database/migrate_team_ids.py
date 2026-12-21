from database.init_db import connect_db


def migrate_team_ids():

    connection = connect_db()

    try:
        table = connection.execute(
            """
            SELECT sql
            FROM sqlite_master
            WHERE type = 'table' AND name = 'teams'
            """
        ).fetchone()

        if table is None:
            raise RuntimeError("Teams table not found.")

        if "AUTOINCREMENT" in table[0].upper():
            print("Migration already applied.")
            return

        connection.execute("PRAGMA foreign_keys = OFF")
        connection.execute("BEGIN IMMEDIATE")

        connection.execute(
            """
            CREATE TABLE teams_new (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id TEXT NOT NULL,
                name TEXT NOT NULL,
                name_key TEXT NOT NULL,
                tag TEXT NOT NULL,
                tag_key TEXT NOT NULL,
                game TEXT NOT NULL,
                game_key TEXT NOT NULL,
                captain_id TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                UNIQUE (guild_id, game_key, name_key),
                UNIQUE (guild_id, game_key, tag_key)
            )
            """
        )

        connection.execute(
            """
            INSERT INTO teams_new
            SELECT * FROM teams
            """
        )

        connection.execute("DROP TABLE teams")
        connection.execute("ALTER TABLE teams_new RENAME TO teams")

        connection.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_teams_scope
            ON teams(id, guild_id, game_key)
            """
        )

        errors = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if errors:
            raise RuntimeError(
                "Foreign key integrity check failed."
            )

        connection.commit()

        print("Team ID migration completed successfully.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.close()


if __name__ == "__main__":
    migrate_team_ids()