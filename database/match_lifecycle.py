from database.init_db import connect_db


def finalize_match(
    guild_id,
    match_id,
    actor_id,
    can_manage_server
):

    if match_id < 1:
        raise ValueError("Invalid match ID.")

    connection = connect_db()

    try:
        connection.execute("BEGIN IMMEDIATE")

        match = connection.execute(
            """
            SELECT
                m.tournament_id,
                m.match_number,
                m.status,
                t.name,
                t.organizer_id,
                t.status
            FROM tournament_matches AS m
            INNER JOIN tournaments AS t
                ON m.tournament_id = t.id
            WHERE m.id = ? AND t.guild_id = ?
            """,
            (match_id, str(guild_id))
        ).fetchone()

        if match is None:
            raise ValueError("Match not found.")

        (
            tournament_id,
            match_number,
            match_status,
            name,
            organizer_id,
            tournament_status
        ) = match

        if (
            organizer_id != str(actor_id)
            and not can_manage_server
        ):
            raise ValueError(
                "Only the organizer or server managers can finalize matches."
            )

        if tournament_status != "running":
            raise ValueError("The tournament must be running.")

        if match_status != "open":
            raise ValueError("This match has already been finalized.")

        expected_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM tournament_registrations
            WHERE tournament_id = ?
            """,
            (tournament_id,)
        ).fetchone()[0]

        result_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM match_results
            WHERE match_id = ?
            """,
            (match_id,)
        ).fetchone()[0]

        if expected_count < 2:
            raise ValueError("Not enough registered teams.")

        if result_count != expected_count:
            raise ValueError(
                f"Missing results: {result_count}/{expected_count}."
            )

        connection.execute(
            """
            UPDATE tournament_matches
            SET status = 'finalized',
                finalized_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (match_id,)
        )

        connection.commit()

        return name, match_number, result_count

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()