import sqlite3

from database.init_db import DB_PATH


def create_team(guild_id, name, tag, game, captain_id):

    name = name.strip()
    tag = tag.strip()
    game = game.strip()

    if not 2 <= len(name) <= 40:
        raise ValueError("Team name must contain 2 to 40 characters.")

    if not 2 <= len(tag) <= 10:
        raise ValueError("Team tag must contain 2 to 10 characters.")

    if not 2 <= len(game) <= 40:
        raise ValueError("Game name must contain 2 to 40 characters.")

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.execute(
            """
            INSERT INTO teams (
                guild_id,
                name,
                name_key,
                tag,
                tag_key,
                game,
                game_key,
                captain_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT DO NOTHING
            """,
            (
                str(guild_id),
                name,
                name.casefold(),
                tag,
                tag.casefold(),
                game,
                game.casefold(),
                str(captain_id)
            )
        )

        if cursor.rowcount == 0:
            raise ValueError("This team name or tag already exists.")

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


def list_teams(guild_id, page=1):

    if page < 1:
        raise ValueError("Page must be greater than zero.")

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.execute(
            """
            SELECT id, name, tag, game, captain_id
            FROM teams
            WHERE guild_id = ?
            ORDER BY id
            LIMIT ? OFFSET ?
            """,
            (str(guild_id), 11, (page - 1) * 10)
        )

        return cursor.fetchall()

    finally:
        connection.close()


def get_team(guild_id, team_id):

    if team_id < 1:
        raise ValueError("Invalid team ID.")

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.execute(
            """
            SELECT id, name, tag, game, captain_id, created_at
            FROM teams
            WHERE guild_id = ? AND id = ?
            """,
            (str(guild_id), team_id)
        )

        return cursor.fetchone()

    finally:
        connection.close()