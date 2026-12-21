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