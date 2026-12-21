from database.init_db import connect_db


def list_tournaments(guild_id, page=1):

    if page < 1:
        raise ValueError("Page must be greater than zero.")

    connection = connect_db()

    try:
        cursor = connection.execute(
            """
            SELECT
                t.id,
                t.name,
                t.game,
                t.format,
                t.max_teams,
                t.status,
                COUNT(r.team_id)
            FROM tournaments AS t
            LEFT JOIN tournament_registrations AS r
                ON t.id = r.tournament_id
            WHERE t.guild_id = ?
            GROUP BY t.id
            ORDER BY t.id DESC
            LIMIT ? OFFSET ?
            """,
            (str(guild_id), 11, (page - 1) * 10)
        )

        return cursor.fetchall()

    finally:
        connection.close()


def get_tournament(guild_id, tournament_id):

    if tournament_id < 1:
        raise ValueError("Invalid tournament ID.")

    connection = connect_db()

    try:
        cursor = connection.execute(
            """
            SELECT
                t.id,
                t.name,
                t.game,
                t.format,
                t.max_teams,
                t.status,
                t.organizer_id,
                t.created_at,
                COUNT(r.team_id)
            FROM tournaments AS t
            LEFT JOIN tournament_registrations AS r
                ON t.id = r.tournament_id
            WHERE t.guild_id = ? AND t.id = ?
            GROUP BY t.id
            """,
            (str(guild_id), tournament_id)
        )

        return cursor.fetchone()

    finally:
        connection.close()


def get_registered_teams(guild_id, tournament_id, page=1):

    if tournament_id < 1:
        raise ValueError("Invalid tournament ID.")

    if page < 1:
        raise ValueError("Page must be greater than zero.")

    connection = connect_db()

    try:
        connection.execute("BEGIN")

        tournament = connection.execute(
            """
            SELECT name
            FROM tournaments
            WHERE id = ? AND guild_id = ?
            """,
            (tournament_id, str(guild_id))
        ).fetchone()

        if tournament is None:
            raise ValueError("Tournament not found.")

        teams = connection.execute(
            """
            SELECT
                t.id,
                t.name,
                t.tag,
                t.captain_id
            FROM tournament_registrations AS r
            INNER JOIN teams AS t
                ON r.team_id = t.id
            WHERE r.tournament_id = ?
                AND r.guild_id = ?
            ORDER BY r.registered_at, t.id
            LIMIT ? OFFSET ?
            """,
            (
                tournament_id,
                str(guild_id),
                11,
                (page - 1) * 10
            )
        ).fetchall()

        return tournament[0], teams

    finally:
        connection.close()