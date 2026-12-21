from database.init_db import connect_db
from scoring.apex import get_placement_points, calculate_apex_score


def save_match_result(
    guild_id,
    match_id,
    team_id,
    actor_id,
    can_manage_server,
    placement,
    kills
):

    if match_id < 1 or team_id < 1:
        raise ValueError("Invalid match or team ID.")

    placement_points = get_placement_points(placement)
    total_points = calculate_apex_score(placement, kills)

    connection = connect_db()

    try:
        connection.execute("BEGIN IMMEDIATE")

        match = connection.execute(
            """
            SELECT
                m.tournament_id,
                m.match_number,
                m.status,
                t.status,
                t.organizer_id
            FROM tournament_matches AS m
            INNER JOIN tournaments AS t
                ON m.tournament_id = t.id
            WHERE m.id = ? AND t.guild_id = ?
            """,
            (match_id, str(guild_id))
        ).fetchone()

        if match is None:
            raise ValueError("Match not found.")

        tournament_id, match_number, match_status, status, organizer = match

        if (
            organizer != str(actor_id)
            and not can_manage_server
        ):
            raise ValueError(
                "Only the organizer or server managers can record results."
            )

        if status != "running":
            raise ValueError("The tournament must be running.")

        if match_status != "open":
            raise ValueError("This match has already been finalized.")

        team = connection.execute(
            """
            SELECT t.name, t.tag
            FROM tournament_registrations AS r
            INNER JOIN teams AS t
                ON r.team_id = t.id
            WHERE r.tournament_id = ?
                AND r.team_id = ?
                AND r.guild_id = ?
            """,
            (tournament_id, team_id, str(guild_id))
        ).fetchone()

        if team is None:
            raise ValueError("This team is not registered for the tournament.")

        registered_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM tournament_registrations
            WHERE tournament_id = ?
            """,
            (tournament_id,)
        ).fetchone()[0]

        if placement > registered_count:
            raise ValueError(
                "Placement exceeds the number of registered teams."
            )

        occupied = connection.execute(
            """
            SELECT team_id
            FROM match_results
            WHERE match_id = ?
                AND placement = ?
                AND team_id != ?
            """,
            (match_id, placement, team_id)
        ).fetchone()

        if occupied is not None:
            raise ValueError("This placement is already assigned.")

        connection.execute(
            """
            INSERT INTO match_results (
                match_id,
                tournament_id,
                team_id,
                placement,
                kills,
                placement_points,
                recorded_by
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT (match_id, team_id)
            DO UPDATE SET
                placement = excluded.placement,
                kills = excluded.kills,
                placement_points = excluded.placement_points,
                recorded_by = excluded.recorded_by,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                match_id,
                tournament_id,
                team_id,
                placement,
                kills,
                placement_points,
                str(actor_id)
            )
        )

        connection.commit()

        return team[0], team[1], match_number, placement_points, total_points

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()