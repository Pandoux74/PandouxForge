import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from database.init_db import init_db
from database.team_repository import create_team
from database.tournament_repository import create_tournament
from database.tournament_queries import (
    get_tournament,
    get_registered_teams
)
from database.registration_repository import (
    register_team,
    unregister_team
)
from database.tournament_lifecycle import change_tournament_status


class TestTournaments(unittest.TestCase):

    def setUp(self):

        temp_dir = TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)

        test_db = Path(temp_dir.name) / "test.db"

        patcher = patch("database.init_db.DB_PATH", test_db)
        patcher.start()
        self.addCleanup(patcher.stop)

        init_db()

        self.guild_id = 100
        self.organizer_id = 1000

        self.tournament_id = create_tournament(
            self.guild_id,
            "ArenaForge Championship",
            "Apex Legends",
            self.organizer_id,
            "battle_royale",
            2
        )

        self.team_one = create_team(
            self.guild_id,
            "Red Pandas",
            "RPD",
            "Apex Legends",
            1000
        )

        self.team_two = create_team(
            self.guild_id,
            "Blue Wolves",
            "BW",
            "Apex Legends",
            2000
        )

    def register_two_teams(self):

        register_team(
            self.guild_id,
            self.tournament_id,
            self.team_one,
            1000
        )

        register_team(
            self.guild_id,
            self.tournament_id,
            self.team_two,
            2000
        )

    def test_create_tournament(self):

        tournament = get_tournament(
            self.guild_id,
            self.tournament_id
        )

        self.assertIsNotNone(tournament)
        self.assertEqual(tournament[5], "open")

    def test_duplicate_tournament(self):

        with self.assertRaises(ValueError):
            create_tournament(
                self.guild_id,
                "ARENAFORGE CHAMPIONSHIP",
                "apex legends",
                self.organizer_id,
                "battle_royale",
                20
            )

    def test_register_team(self):

        register_team(
            self.guild_id,
            self.tournament_id,
            self.team_one,
            1000
        )

        tournament = get_tournament(
            self.guild_id,
            self.tournament_id
        )

        self.assertEqual(tournament[8], 1)

    def test_duplicate_registration(self):

        register_team(
            self.guild_id,
            self.tournament_id,
            self.team_one,
            1000
        )

        with self.assertRaises(ValueError):
            register_team(
                self.guild_id,
                self.tournament_id,
                self.team_one,
                1000
            )

    def test_wrong_game(self):

        team = create_team(
            self.guild_id,
            "Valorant Team",
            "VLT",
            "Valorant",
            3000
        )

        with self.assertRaises(ValueError):
            register_team(
                self.guild_id,
                self.tournament_id,
                team,
                3000
            )

    def test_unauthorized_registration(self):

        with self.assertRaises(ValueError):
            register_team(
                self.guild_id,
                self.tournament_id,
                self.team_one,
                9999
            )

    def test_tournament_capacity(self):

        self.register_two_teams()

        team_three = create_team(
            self.guild_id,
            "Golden Eagles",
            "GE",
            "Apex Legends",
            3000
        )

        with self.assertRaisesRegex(ValueError, "This tournament is full"):
            register_team(
                self.guild_id,
                self.tournament_id,
                team_three,
                3000
            )

    def test_unregister_team(self):

        register_team(
            self.guild_id,
            self.tournament_id,
            self.team_one,
            1000
        )

        unregister_team(
            self.guild_id,
            self.tournament_id,
            self.team_one,
            1000
        )

        tournament = get_tournament(
            self.guild_id,
            self.tournament_id
        )

        self.assertEqual(tournament[8], 0)

    def test_list_participants(self):

        self.register_two_teams()

        name, teams = get_registered_teams(
            self.guild_id,
            self.tournament_id
        )

        self.assertEqual(name, "ArenaForge Championship")
        self.assertEqual(len(teams), 2)

    def test_start_without_enough_teams(self):

        with self.assertRaises(ValueError):
            change_tournament_status(
                self.guild_id,
                self.tournament_id,
                self.organizer_id,
                False,
                "running"
            )

    def test_start_tournament(self):

        self.register_two_teams()

        change_tournament_status(
            self.guild_id,
            self.tournament_id,
            self.organizer_id,
            False,
            "running"
        )

        tournament = get_tournament(
            self.guild_id,
            self.tournament_id
        )

        self.assertEqual(tournament[5], "running")

    def test_unregister_after_start(self):

        self.register_two_teams()

        change_tournament_status(
            self.guild_id,
            self.tournament_id,
            self.organizer_id,
            False,
            "running"
        )

        with self.assertRaises(ValueError):
            unregister_team(
                self.guild_id,
                self.tournament_id,
                self.team_one,
                1000
            )

    def test_unauthorized_status_change(self):

        with self.assertRaises(ValueError):
            change_tournament_status(
                self.guild_id,
                self.tournament_id,
                9999,
                False,
                "cancelled"
            )

    def test_cancelled_tournament_cannot_restart(self):

        change_tournament_status(
            self.guild_id,
            self.tournament_id,
            self.organizer_id,
            False,
            "cancelled"
        )

        with self.assertRaises(ValueError):
            change_tournament_status(
                self.guild_id,
                self.tournament_id,
                self.organizer_id,
                False,
                "running"
            )

    def test_guild_isolation(self):

        tournament = get_tournament(
            999,
            self.tournament_id
        )

        self.assertIsNone(tournament)


if __name__ == "__main__":
    unittest.main()