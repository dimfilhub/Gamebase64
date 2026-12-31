"""Run: python3 -m unittest test_data_layout"""
import tempfile
import unittest
from pathlib import Path

from data_layout import packaged_root


class DataLayoutTest(unittest.TestCase):
    def test_packaged_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            exe, home = tmp / "Gamebase64.app/Contents/MacOS/Gamebase64", tmp / "home"
            library = home / "Library/Application Support/Gamebase64"
            self.assertEqual(packaged_root(exe, "darwin", home), library)
            (tmp / "gbc64.sqlite3").write_text("x")  # existing setup beside the app
            self.assertEqual(packaged_root(exe, "darwin", home), tmp)
            self.assertEqual(packaged_root(tmp / "bin/Gamebase64", "linux", home), tmp / "bin")


if __name__ == "__main__":
    unittest.main()
