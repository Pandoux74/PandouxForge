import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from database.init_db import connect_db, SCHEMA_PATH
from database.migrate_team_ids import migrate_team_ids
from database.team_repository import (
    create_team,
    get_team,
    get_team_members
)
from database.ownership_repository import delete_team
from database.tournament_repository import create_tournament
from database.registration_repository import register_team
from database.tournament_queries import get_tournament


class TestMigrations(unittest.TestCase):

    def setUp(self):

        temp_dir = TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)

        test_db = Path(temp_dir.name) / "migration_test.db"

        patcher = patch("database.init_db.DB_PATH", test_db)
        patcher.start()
        self.addCleanup(patcher.stop)

        old_schema = SCHEMA_PATH.read_text(
            encoding="utf-8"
        ).replace(
            "id INTEGER PRIMARY KEY AUTOINCREMENT",
            "id INTEGER PRIMARY KEY",
            1
        )

        connection = connect_db()

        try:
            connection.executescript(old_schema)
            connection.commit()

        finally:
            connection.close()

        self.guild_id = 100

        self.team_id = create_team(
            self.guild_id,
            "Red Pandas",
            "RPD",
            "Apex Legends",
            1000
        )

        self.tournament_id = create_tournament(
            self.guild_id,
            "Test Championship",
            "Apex Legends",
            1000,
            "battle_royale",
            20
        )

        register_team(
            self.guild_id,
            self.tournament_id,
            self.team_id,
            1000
        )

    def test_migration_preserves_data(self):

        migrate_team_ids()

        team = get_team(self.guild_id, self.team_id)

        members = get_team_members(
            self.guild_id,
            self.team_id
        )

        tournament = get_tournament(
            self.guild_id,
            self.tournament_id
        )

        self.assertEqual(team[1], "Red Pandas")
        self.assertEqual(len(members), 1)
        self.assertEqual(tournament[8], 1)

        connection = connect_db()

        try:
            errors = connection.execute(
                "PRAGMA foreign_key_check"
            ).fetchall()

            self.assertEqual(errors, [])

        finally:
            connection.close()

    def test_team_ids_are_not_reused(self):

        migrate_team_ids()

        temporary_id = create_team(
            self.guild_id,
            "Temporary Team",
            "TMP",
            "Apex Legends",
            2000
        )

        delete_team(
            self.guild_id,
            temporary_id,
            2000,
            "Temporary Team"
        )

        new_id = create_team(
            self.guild_id,
            "New Team",
            "NEW",
            "Apex Legends",
            3000
        )

        self.assertGreater(new_id, temporary_id)

    def test_migration_is_idempotent(self):

        migrate_team_ids()
        migrate_team_ids()

        team = get_team(self.guild_id, self.team_id)

        self.assertIsNotNone(team)
        self.assertEqual(team[1], "Red Pandas")


if __name__ == "__main__":
    unittest.main()