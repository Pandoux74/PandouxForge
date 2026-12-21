from database.init_db import connect_db


def get_tournament_leaderboard(guild_id, tournament_id):
    """Return the overall Apex tournament standings."""

    if tournament_id < 1:
        raise ValueError("Invalid tournament ID.")

    connection = connect_db()

    try:
        connection.execute("BEGIN")

        tournament = connection.execute(
            """
            SELECT name, status, game_key, format
            FROM tournaments
            WHERE id = ? AND guild_id = ?
            """,
            (tournament_id, str(guild_id)),
        ).fetchone()

        if tournament is None:
            raise ValueError("Tournament not found.")

        name, status, game_key, tournament_format = tournament

        if (
            game_key != "apex legends"
            or tournament_format != "battle_royale"
        ):
            raise ValueError(
                "This leaderboard is only available "
                "for Apex Legends Battle Royale tournaments."
            )

        finalized_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM tournament_matches
            WHERE tournament_id = ?
              AND status = 'finalized'
            """,
            (tournament_id,),
        ).fetchone()[0]

        standings = connection.execute(
            """
            SELECT
                t.name,
                t.tag,
                COALESCE(s.matches_played, 0),
                COALESCE(s.total_kills, 0),
                COALESCE(s.total_placement_points, 0),
                COALESCE(s.total_points, 0)
            FROM tournament_registrations AS tr

            INNER JOIN teams AS t
                ON t.id = tr.team_id

            LEFT JOIN (
                SELECT
                    r.team_id,
                    COUNT(*) AS matches_played,
                    SUM(r.kills) AS total_kills,
                    SUM(r.placement_points)
                        AS total_placement_points,
                    SUM(r.placement_points + r.kills)
                        AS total_points
                FROM match_results AS r

                INNER JOIN tournament_matches AS m
                    ON m.id = r.match_id
                    AND m.tournament_id = r.tournament_id

                WHERE m.tournament_id = ?
                  AND m.status = 'finalized'

                GROUP BY r.team_id
            ) AS s
                ON s.team_id = t.id

            WHERE tr.tournament_id = ?

            ORDER BY
                COALESCE(s.total_points, 0) DESC,
                t.name COLLATE NOCASE ASC,
                t.id ASC
            """,
            (tournament_id, tournament_id),
        ).fetchall()

        return name, status, finalized_count, standings

    finally:
        connection.close()