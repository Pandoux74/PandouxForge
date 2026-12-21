from database.init_db import connect_db


VALID_TRANSITIONS = {
    "open": ("running", "cancelled"),
    "running": ("finished", "cancelled"),
    "finished": (),
    "cancelled": ()
}


def change_tournament_status(
    guild_id,
    tournament_id,
    actor_id,
    can_manage_server,
    new_status
):

    if tournament_id < 1:
        raise ValueError("Invalid tournament ID.")

    connection = connect_db()

    try:
        connection.execute("BEGIN IMMEDIATE")

        tournament = connection.execute(
            """
            SELECT name, organizer_id, status
            FROM tournaments
            WHERE id = ? AND guild_id = ?
            """,
            (tournament_id, str(guild_id))
        ).fetchone()

        if tournament is None:
            raise ValueError("Tournament not found.")

        name, organizer_id, current_status = tournament

        if (
            organizer_id != str(actor_id)
            and not can_manage_server
        ):
            raise ValueError(
                "Only the organizer or server managers can manage this tournament."
            )

        if new_status not in VALID_TRANSITIONS.get(current_status, ()):

            raise ValueError(
                f"Cannot change status from {current_status} to {new_status}."
            )

        if new_status == "running":

            count = connection.execute(
                """
                SELECT COUNT(*)
                FROM tournament_registrations
                WHERE tournament_id = ?
                """,
                (tournament_id,)
            ).fetchone()[0]

            if count < 2:
                raise ValueError(
                    "At least two registered teams are required."
                )

        connection.execute(
            """
            UPDATE tournaments
            SET status = ?
            WHERE id = ? AND guild_id = ?
            """,
            (new_status, tournament_id, str(guild_id))
        )

        connection.commit()

        return name, new_status

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()