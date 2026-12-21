import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from database.init_db import init_db, connect_db

from database.team_repository import (
    create_team,
    get_team,
    list_teams,
    get_team_members
)

from database.invitation_repository import (
    invite_member,
    accept_invitation
)

from database.membership_repository import (
    leave_team,
    kick_member
)

from database.ownership_repository import (
    transfer_ownership,
    delete_team
)


class TestTeams(unittest.TestCase):

    def setUp(self):

        temp_dir = TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)

        test_db = Path(temp_dir.name) / "test.db"

        patcher = patch("database.init_db.DB_PATH", test_db)
        patcher.start()
        self.addCleanup(patcher.stop)

        init_db()

        self.guild_id = 100
        self.captain_id = 1000
        self.player_id = 2000

        self.team_id = create_team(
            self.guild_id,
            "Red Pandas",
            "RPD",
            "Apex Legends",
            self.captain_id
        )

    def test_create_team(self):

        team = get_team(self.guild_id, self.team_id)

        self.assertIsNotNone(team)
        self.assertEqual(team[1], "Red Pandas")
        self.assertEqual(team[2], "RPD")

    def test_duplicate_team(self):

        with self.assertRaises(ValueError):
            create_team(
                self.guild_id,
                "RED PANDAS",
                "rpd",
                "apex legends",
                self.captain_id
            )

    def test_invalid_team_name(self):

        with self.assertRaises(ValueError):
            create_team(
                self.guild_id,
                "A",
                "ABC",
                "Apex Legends",
                self.captain_id
            )

    def test_captain_is_member(self):

        members = get_team_members(
            self.guild_id,
            self.team_id
        )

        self.assertEqual(len(members), 1)
        self.assertEqual(members[0][0], str(self.captain_id))

    def test_guild_isolation(self):

        team = get_team(999, self.team_id)

        self.assertIsNone(team)
        self.assertEqual(list_teams(999), [])

    def test_unauthorized_invitation(self):

        with self.assertRaisesRegex(ValueError, "Only the team captain"):
            invite_member(
                self.guild_id,
                self.team_id,
                self.player_id,
                3000
            )

    def test_accept_invitation(self):

        invite_member(
            self.guild_id,
            self.team_id,
            self.captain_id,
            self.player_id
        )

        accept_invitation(
            self.guild_id,
            self.team_id,
            self.player_id
        )

        members = get_team_members(
            self.guild_id,
            self.team_id
        )

        self.assertEqual(len(members), 2)

    def test_join_without_invitation(self):

        with self.assertRaisesRegex(ValueError, "No valid invitation"):
            accept_invitation(
                self.guild_id,
                self.team_id,
                self.player_id
            )

    def test_captain_cannot_leave(self):

        with self.assertRaises(ValueError):
            leave_team(
                self.guild_id,
                self.team_id,
                self.captain_id
            )

    def test_unauthorized_kick(self):

        with self.assertRaisesRegex(ValueError, "Only the captain"):
            kick_member(
                self.guild_id,
                self.team_id,
                self.player_id,
                self.captain_id
            )

    def test_transfer_ownership(self):

        invite_member(
            self.guild_id,
            self.team_id,
            self.captain_id,
            self.player_id
        )

        accept_invitation(
            self.guild_id,
            self.team_id,
            self.player_id
        )

        transfer_ownership(
            self.guild_id,
            self.team_id,
            self.captain_id,
            self.player_id
        )

        team = get_team(self.guild_id, self.team_id)

        self.assertEqual(team[4], str(self.player_id))

    def test_delete_team(self):

        invite_member(
            self.guild_id,
            self.team_id,
            self.captain_id,
            self.player_id
        )

        delete_team(
            self.guild_id,
            self.team_id,
            self.captain_id,
            "Red Pandas"
        )

        self.assertIsNone(
            get_team(self.guild_id, self.team_id)
        )

        connection = connect_db()

        try:
            for table in ("team_members", "team_invitations"):

                count = connection.execute(
                    f"SELECT COUNT(*) FROM {table} WHERE team_id = ?",
                    (self.team_id,)
                ).fetchone()[0]

                self.assertEqual(count, 0)

        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main()