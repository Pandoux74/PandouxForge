from database.init_db import connect_db


def transfer_ownership(guild_id, team_id, captain_id, new_captain_id):

    if team_id < 1:
        raise ValueError("Invalid team ID.")

    captain_id = str(captain_id)
    new_captain_id = str(new_captain_id)

    if captain_id == new_captain_id:
        raise ValueError("You are already the team captain.")

    connection = connect_db()

    try:
        connection.execute("BEGIN IMMEDIATE")

        team = connection.execute(
            """
            SELECT name, tag, captain_id
            FROM teams
            WHERE id = ? AND guild_id = ?
            """,
            (team_id, str(guild_id))
        ).fetchone()

        if team is None:
            raise ValueError("Team not found.")

        name, tag, current_captain = team

        if current_captain != captain_id:
            raise ValueError("Only the captain can transfer ownership.")

        member = connection.execute(
            """
            SELECT user_id
            FROM team_members
            WHERE team_id = ? AND user_id = ?
            """,
            (team_id, new_captain_id)
        ).fetchone()

        if member is None:
            raise ValueError("The new captain must be a team member.")

        connection.execute(
            """
            UPDATE teams
            SET captain_id = ?
            WHERE id = ? AND guild_id = ?
            """,
            (new_captain_id, team_id, str(guild_id))
        )

        connection.execute(
            """
            DELETE FROM team_invitations
            WHERE team_id = ?
            """,
            (team_id,)
        )

        connection.commit()

        return name, tag

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def delete_team(guild_id, team_id, captain_id, confirm_name):

    if team_id < 1:
        raise ValueError("Invalid team ID.")

    connection = connect_db()

    try:
        connection.execute("BEGIN IMMEDIATE")

        team = connection.execute(
            """
            SELECT name, tag, captain_id
            FROM teams
            WHERE id = ? AND guild_id = ?
            """,
            (team_id, str(guild_id))
        ).fetchone()

        if team is None:
            raise ValueError("Team not found.")

        name, tag, current_captain = team

        if current_captain != str(captain_id):
            raise ValueError("Only the captain can delete this team.")

        if confirm_name.strip().casefold() != name.casefold():
            raise ValueError("The confirmation name does not match.")

        connection.execute(
            """
            DELETE FROM teams
            WHERE id = ? AND guild_id = ?
            """,
            (team_id, str(guild_id))
        )

        connection.commit()

        return name, tag

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()