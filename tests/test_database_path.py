import os
import sys
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sqlite import db_helper


class DatabasePathTests(unittest.TestCase):
    def test_uses_xdg_data_home_and_initializes_directory(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            data_home = Path(temp_dir) / "data"
            with patch.dict(os.environ, {"XDG_DATA_HOME": str(data_home)}):
                with patch("sqlite.db_helper._migrate_legacy_database") as migrate:
                    path = Path(db_helper.get_database_path())

            self.assertEqual(path, data_home / "spa-reader" / "books.db")
            self.assertTrue(path.parent.is_dir())
            migrate.assert_called_once_with(path)

    def test_migrates_a_compatible_legacy_database(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            legacy_path = root / "books.db"
            data_home = root / "data"

            with patch("sqlite.Path.cwd", return_value=root):
                db_helper.create_tables(str(legacy_path))
                with closing(sqlite3.connect(legacy_path)) as connection:
                    with connection:
                        connection.execute(
                            "INSERT INTO book (title, normalized_key) VALUES (?, ?)",
                            ("Legacy title", "legacy title|unknown"),
                        )

                with patch.dict(os.environ, {"XDG_DATA_HOME": str(data_home)}):
                    migrated_path = db_helper.get_database_path()

            view = db_helper.fetch_highlight_view(migrated_path)
            self.assertEqual(view["title"], "Legacy title")

    def test_migrates_database_from_previous_data_directory(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            legacy_path = root / "data" / "books.db"
            legacy_path.parent.mkdir()
            data_home = root / "xdg"

            with patch("sqlite.Path.cwd", return_value=root):
                db_helper.create_tables(str(legacy_path))
                with closing(sqlite3.connect(legacy_path)) as connection:
                    with connection:
                        connection.execute(
                            "INSERT INTO book (title, normalized_key) VALUES (?, ?)",
                            ("Previous default", "previous default|unknown"),
                        )

                with patch.dict(os.environ, {"XDG_DATA_HOME": str(data_home)}):
                    migrated_path = db_helper.get_database_path()

            view = db_helper.fetch_highlight_view(migrated_path)
            self.assertEqual(view["title"], "Previous default")


if __name__ == "__main__":
    unittest.main()
