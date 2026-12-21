from database.init_db import connect_db


def register_team(guild_id, tournament_id, team_id, captain_id):

    if tournament_id < 1 or team_id < 1:
        raise ValueError("Invalid tournament or team ID.")

    guild_id = str(guild_id)
    captain_id = str(captain_id)

    connection = connect_db()

    try:
        connection.execute("BEGIN IMMEDIATE")

        tournament = connection.execute(
            """
            SELECT name, game_key, max_teams, status
            FROM tournaments
            WHERE id = ? AND guild_id = ?
            """,
            (tournament_id, guild_id)
        ).fetchone()

        if tournament is None:
            raise ValueError("Tournament not found.")

        tournament_name, tournament_game, maximum, status = tournament

        if status != "open":
            raise ValueError("Tournament registrations are closed.")

        team = connection.execute(
            """
            SELECT name, tag, game_key, captain_id
            FROM teams
            WHERE id = ? AND guild_id = ?
            """,
            (team_id, guild_id)
        ).fetchone()

        if team is None:
            raise ValueError("Team not found.")

        team_name, tag, team_game, current_captain = team

        if current_captain != captain_id:
            raise ValueError("Only the team captain can register the team.")

        if team_game != tournament_game:
            raise ValueError("The team and tournament games do not match.")

        registration = connection.execute(
            """
            SELECT team_id
            FROM tournament_registrations
            WHERE tournament_id = ? AND team_id = ?
            """,
            (tournament_id, team_id)
        ).fetchone()

        if registration is not None:
            raise ValueError("This team is already registered.")

        count = connection.execute(
            """
            SELECT COUNT(*)
            FROM tournament_registrations
            WHERE tournament_id = ?
            """,
            (tournament_id,)
        ).fetchone()[0]

        if count >= maximum:
            raise ValueError("This tournament is full.")

        connection.execute(
            """
            INSERT INTO tournament_registrations (
                tournament_id,
                team_id,
                guild_id,
                game_key,
                registered_by
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                tournament_id,
                team_id,
                guild_id,
                tournament_game,
                captain_id
            )
        )

        connection.commit()

        return tournament_name, team_name, tag, count + 1, maximum

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def unregister_team(guild_id, tournament_id, team_id, captain_id):

    if tournament_id < 1 or team_id < 1:
        raise ValueError("Invalid tournament or team ID.")

    guild_id = str(guild_id)
    captain_id = str(captain_id)

    connection = connect_db()

    try:
        connection.execute("BEGIN IMMEDIATE")

        tournament = connection.execute(
            """
            SELECT name, max_teams, status
            FROM tournaments
            WHERE id = ? AND guild_id = ?
            """,
            (tournament_id, guild_id)
        ).fetchone()

        if tournament is None:
            raise ValueError("Tournament not found.")

        tournament_name, maximum, status = tournament

        if status != "open":
            raise ValueError("Tournament registrations are closed.")

        team = connection.execute(
            """
            SELECT name, tag, captain_id
            FROM teams
            WHERE id = ? AND guild_id = ?
            """,
            (team_id, guild_id)
        ).fetchone()

        if team is None:
            raise ValueError("Team not found.")

        team_name, tag, current_captain = team

        if current_captain != captain_id:
            raise ValueError("Only the captain can unregister the team.")

        cursor = connection.execute(
            """
            DELETE FROM tournament_registrations
            WHERE tournament_id = ?
                AND team_id = ?
                AND guild_id = ?
            """,
            (tournament_id, team_id, guild_id)
        )

        if cursor.rowcount == 0:
            raise ValueError("This team is not registered.")

        count = connection.execute(
            """
            SELECT COUNT(*)
            FROM tournament_registrations
            WHERE tournament_id = ?
            """,
            (tournament_id,)
        ).fetchone()[0]

        connection.commit()

        return tournament_name, team_name, tag, count, maximum

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()