from database.init_db import connect_db


def remove_member(guild_id, team_id, actor_id, user_id, kick=False):

    if team_id < 1:
        raise ValueError("Invalid team ID.")

    actor_id = str(actor_id)
    user_id = str(user_id)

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

        name, tag, captain_id = team

        if kick:
            if actor_id != captain_id:
                raise ValueError("Only the captain can remove players.")

        elif actor_id != user_id:
            raise ValueError("You cannot remove another player.")

        if user_id == captain_id:
            raise ValueError(
                "The captain must transfer ownership before leaving."
            )

        cursor = connection.execute(
            """
            DELETE FROM team_members
            WHERE team_id = ? AND user_id = ?
            """,
            (team_id, user_id)
        )

        if cursor.rowcount == 0:
            raise ValueError("This player is not a team member.")

        connection.commit()

        return name, tag

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def leave_team(guild_id, team_id, user_id):

    return remove_member(
        guild_id,
        team_id,
        user_id,
        user_id
    )


def kick_member(guild_id, team_id, captain_id, user_id):

    return remove_member(
        guild_id,
        team_id,
        captain_id,
        user_id,
        kick=True
    )