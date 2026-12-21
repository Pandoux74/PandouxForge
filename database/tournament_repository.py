from database.init_db import connect_db


VALID_FORMATS = (
    "battle_royale",
    "single_elimination",
    "round_robin"
)


def create_tournament(
    guild_id,
    name,
    game,
    organizer_id,
    tournament_format,
    max_teams
):

    name = name.strip()
    game = game.strip()

    if not 3 <= len(name) <= 60:
        raise ValueError(
            "Tournament name must contain 3 to 60 characters."
        )

    if not 2 <= len(game) <= 40:
        raise ValueError(
            "Game name must contain 2 to 40 characters."
        )

    if tournament_format not in VALID_FORMATS:
        raise ValueError("Invalid tournament format.")

    if not 2 <= max_teams <= 256:
        raise ValueError("Tournament capacity must be between 2 and 256.")

    connection = connect_db()

    try:
        cursor = connection.execute(
            """
            INSERT INTO tournaments (
                guild_id,
                name,
                name_key,
                game,
                game_key,
                organizer_id,
                format,
                max_teams
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT DO NOTHING
            """,
            (
                str(guild_id),
                name,
                name.casefold(),
                game,
                game.casefold(),
                str(organizer_id),
                tournament_format,
                max_teams
            )
        )

        if cursor.rowcount == 0:
            raise ValueError("This tournament already exists.")

        connection.commit()

        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()