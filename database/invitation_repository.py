from database.init_db import connect_db


def invite_member(guild_id, team_id, captain_id, user_id):

    if team_id < 1:
        raise ValueError("Invalid team ID.")

    if str(captain_id) == str(user_id):
        raise ValueError("You cannot invite yourself.")

    connection = connect_db()

    try:
        connection.execute("BEGIN IMMEDIATE")

        team = connection.execute(
            """
            SELECT captain_id
            FROM teams
            WHERE id = ? AND guild_id = ?
            """,
            (team_id, str(guild_id))
        ).fetchone()

        if team is None:
            raise ValueError("Team not found.")

        if team[0] != str(captain_id):
            raise ValueError("Only the team captain can invite players.")

        member = connection.execute(
            """
            SELECT user_id
            FROM team_members
            WHERE team_id = ? AND user_id = ?
            """,
            (team_id, str(user_id))
        ).fetchone()

        if member is not None:
            raise ValueError("This player is already a team member.")

        invitation = connection.execute(
            """
            SELECT user_id
            FROM team_invitations
            WHERE team_id = ?
                AND user_id = ?
                AND expires_at > CURRENT_TIMESTAMP
            """,
            (team_id, str(user_id))
        ).fetchone()

        if invitation is not None:
            raise ValueError("This player already has an invitation.")

        connection.execute(
            """
            INSERT INTO team_invitations (
                team_id,
                user_id,
                invited_by,
                created_at,
                expires_at
            )
            VALUES (?, ?, ?, CURRENT_TIMESTAMP, datetime('now', '+2 days'))
            ON CONFLICT (team_id, user_id)
            DO UPDATE SET
                invited_by = excluded.invited_by,
                created_at = excluded.created_at,
                expires_at = excluded.expires_at
            """,
            (team_id, str(user_id), str(captain_id))
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def accept_invitation(guild_id, team_id, user_id):

    if team_id < 1:
        raise ValueError("Invalid team ID.")

    connection = connect_db()

    try:
        connection.execute("BEGIN IMMEDIATE")

        team = connection.execute(
            """
            SELECT name, tag
            FROM teams
            WHERE id = ? AND guild_id = ?
            """,
            (team_id, str(guild_id))
        ).fetchone()

        if team is None:
            raise ValueError("Team not found.")

        member = connection.execute(
            """
            SELECT user_id
            FROM team_members
            WHERE team_id = ? AND user_id = ?
            """,
            (team_id, str(user_id))
        ).fetchone()

        if member is not None:
            raise ValueError("You are already a member of this team.")

        invitation = connection.execute(
            """
            SELECT user_id
            FROM team_invitations
            WHERE team_id = ?
                AND user_id = ?
                AND expires_at > CURRENT_TIMESTAMP
            """,
            (team_id, str(user_id))
        ).fetchone()

        if invitation is None:
            raise ValueError("No valid invitation found.")

        connection.execute(
            """
            INSERT INTO team_members (team_id, user_id)
            VALUES (?, ?)
            """,
            (team_id, str(user_id))
        )

        connection.execute(
            """
            DELETE FROM team_invitations
            WHERE team_id = ? AND user_id = ?
            """,
            (team_id, str(user_id))
        )

        connection.commit()

        return team

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()