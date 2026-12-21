from database.init_db import connect_db


def get_match_leaderboard(guild_id, match_id):

    if match_id < 1:
        raise ValueError("Invalid match ID.")

    connection = connect_db()

    try:
        connection.execute("BEGIN")

        match = connection.execute(
            """
            SELECT
                t.name,
                m.match_number,
                m.status,
                m.tournament_id
            FROM tournament_matches AS m
            INNER JOIN tournaments AS t
                ON m.tournament_id = t.id
            WHERE m.id = ? AND t.guild_id = ?
            """,
            (match_id, str(guild_id))
        ).fetchone()

        if match is None:
            raise ValueError("Match not found.")

        name, match_number, status, tournament_id = match

        results = connection.execute(
            """
            SELECT
                t.name,
                t.tag,
                r.placement,
                r.kills,
                r.placement_points,
                r.placement_points + r.kills AS total_points
            FROM match_results AS r
            INNER JOIN teams AS t
                ON r.team_id = t.id
            WHERE r.match_id = ?
            ORDER BY total_points DESC, r.placement ASC
            """,
            (match_id,)
        ).fetchall()

        registered_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM tournament_registrations
            WHERE tournament_id = ?
            """,
            (tournament_id,)
        ).fetchone()[0]

        return name, match_number, status, results, registered_count

    finally:
        connection.close()