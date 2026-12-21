from database.init_db import connect_db


VALID_TRANSITIONS = {
    "open": ("running", "cancelled"),
    "running": ("finished", "cancelled"),
    "finished": (),
    "cancelled": (),
}

APEX_MAX_TEAMS = 20


def change_tournament_status(
    guild_id,
    tournament_id,
    actor_id,
    can_manage_server,
    new_status,
):
    if tournament_id < 1:
        raise ValueError("Invalid tournament ID.")

    connection = connect_db()

    try:
        connection.execute("BEGIN IMMEDIATE")

        tournament = connection.execute(
            """
            SELECT name, organizer_id, status, game_key, format
            FROM tournaments
            WHERE id = ? AND guild_id = ?
            """,
            (tournament_id, str(guild_id)),
        ).fetchone()

        if tournament is None:
            raise ValueError("Tournament not found.")

        (
            name,
            organizer_id,
            current_status,
            game_key,
            tournament_format,
        ) = tournament

        is_apex_battle_royale = (
            game_key == "apex legends"
            and tournament_format == "battle_royale"
        )

        # Permission validation

        if (
            organizer_id != str(actor_id)
            and not can_manage_server
        ):
            raise ValueError(
                "Only the organizer or server managers "
                "can manage this tournament."
            )

        # Status transition validation

        if new_status not in VALID_TRANSITIONS.get(
            current_status, ()
        ):
            raise ValueError(
                f"Cannot change status from "
                f"{current_status} to {new_status}."
            )

        # Tournament start validation

        if new_status == "running":

            count = connection.execute(
                """
                SELECT COUNT(*)
                FROM tournament_registrations
                WHERE tournament_id = ?
                """,
                (tournament_id,),
            ).fetchone()[0]

            if count < 2:
                raise ValueError(
                    "At least two registered teams are required."
                )

            if is_apex_battle_royale and count > APEX_MAX_TEAMS:
                raise ValueError(
                    "Apex Legends Battle Royale tournaments "
                    "cannot start with more than 20 teams."
                )

        # Apex tournament completion validation

        if new_status == "finished" and is_apex_battle_royale:

            open_matches = connection.execute(
                """
                SELECT COUNT(*)
                FROM tournament_matches
                WHERE tournament_id = ?
                  AND status = 'open'
                """,
                (tournament_id,),
            ).fetchone()[0]

            if open_matches > 0:
                raise ValueError(
                    "All games must be finalized "
                    "before finishing the tournament."
                )

            finalized_matches = connection.execute(
                """
                SELECT COUNT(*)
                FROM tournament_matches
                WHERE tournament_id = ?
                  AND status = 'finalized'
                """,
                (tournament_id,),
            ).fetchone()[0]

            if finalized_matches == 0:
                raise ValueError(
                    "At least one finalized game is required "
                    "before finishing the tournament."
                )

        # Update tournament status

        connection.execute(
            """
            UPDATE tournaments
            SET status = ?
            WHERE id = ? AND guild_id = ?
            """,
            (new_status, tournament_id, str(guild_id)),
        )

        connection.commit()

        return name, new_status

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()