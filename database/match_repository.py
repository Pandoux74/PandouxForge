from database.init_db import connect_db


def create_match(
    guild_id,
    tournament_id,
    actor_id,
    can_manage_server
):

    if tournament_id < 1:
        raise ValueError("Invalid tournament ID.")

    connection = connect_db()

    try:
        connection.execute("BEGIN IMMEDIATE")

        tournament = connection.execute(
            """
            SELECT name, organizer_id, status, format, game_key
            FROM tournaments
            WHERE id = ? AND guild_id = ?
            """,
            (tournament_id, str(guild_id))
        ).fetchone()

        if tournament is None:
            raise ValueError("Tournament not found.")

        name, organizer_id, status, fmt, game_key = tournament

        if (
            organizer_id != str(actor_id)
            and not can_manage_server
        ):
            raise ValueError(
                "Only the organizer or server managers can create matches."
            )

        if status != "running":
            raise ValueError("The tournament must be running.")

        if fmt != "battle_royale" or game_key != "apex legends":
            raise ValueError("Only Apex Battle Royale is currently supported.")

        count = connection.execute(
            """
            SELECT COUNT(*)
            FROM tournament_registrations
            WHERE tournament_id = ?
            """,
            (tournament_id,)
        ).fetchone()[0]

        if not 2 <= count <= 20:
            raise ValueError(
                "An Apex lobby must contain between 2 and 20 registered teams."
            )

        existing_match = connection.execute(
            """
            SELECT id
            FROM tournament_matches
            WHERE tournament_id = ? AND status = 'open'
            """,
            (tournament_id,)
        ).fetchone()

        if existing_match is not None:
            raise ValueError(
                "Finalize the current match before creating another one."
            )

        match_number = connection.execute(
            """
            SELECT COALESCE(MAX(match_number), 0) + 1
            FROM tournament_matches
            WHERE tournament_id = ?
            """,
            (tournament_id,)
        ).fetchone()[0]

        cursor = connection.execute(
            """
            INSERT INTO tournament_matches (
                tournament_id,
                match_number,
                created_by
            )
            VALUES (?, ?, ?)
            """,
            (tournament_id, match_number, str(actor_id))
        )

        connection.commit()

        return cursor.lastrowid, match_number, name

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()