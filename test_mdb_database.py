"""Run: python3 -m unittest test_mdb_database"""
import lzma
import tempfile
import unittest
import zipfile
from pathlib import Path

from mdb_database import DatabaseError, convert_database, decode_compressed, find_mdb, mdb_from_setup
from repository import GameRepository


class MdbDatabaseTest(unittest.TestCase):
    def test_compressed_text_switches_to_utf16_and_back(self):
        self.assertEqual(decode_compressed(b"isn\0\x19\x20\0t \xe9"), "isn\u2019t \xe9")

    def test_database_is_cut_out_of_the_setup_program(self):
        mdb = (b"\0\1\0\0Standard Jet DB\0".ljust(4096, b"x") + b"\1\1".ljust(4096, b"y")
               + b"\5\1".ljust(4096, b"z"))
        filters = [{"id": lzma.FILTER_LZMA1, "dict_size": 1 << 16, "lc": 3, "lp": 0, "pb": 2}]
        stream = lzma.compress(b"readme" + mdb + b"next file" * 999, lzma.FORMAT_RAW, filters=filters)
        exe = b"MZ code zlb\x1a" + bytes([2 * 45 + 3]) + (1 << 16).to_bytes(4, "little") + stream
        self.assertEqual(mdb_from_setup(exe), mdb)
        with self.assertRaises(DatabaseError):
            mdb_from_setup(b"MZ something else")

    def test_find_loose_or_zipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            self.assertIsNone(find_mdb(tmp / "nowhere"))
            for name in ("games.zip", "db.zip"):  # Games.zip is skipped whatever its case
                with zipfile.ZipFile(tmp / name, "w") as z:
                    z.writestr("GB64/GBC_v19.mdb", b"x")  # dated now
            (tmp / "other.mdb").write_bytes(b"x")
            self.assertEqual(find_mdb(tmp, skip=["Games.zip"]), (tmp / "db.zip", "GB64/GBC_v19.mdb"))
            (tmp / "db.zip").unlink()
            self.assertIsNone(find_mdb(tmp, skip=["Games.zip"]))
            (tmp / "gbc_V19.MDB").write_bytes(b"x")
            self.assertEqual(find_mdb(tmp, skip=["Games.zip"]), (tmp / "gbc_V19.MDB", None))

    def test_bad_file_keeps_current_database(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "GBC_v19.mdb").write_bytes(b"not a database")
            (tmp / "db.sqlite3").write_bytes(b"current")
            with self.assertRaises(DatabaseError):
                convert_database(tmp / "db.sqlite3", *find_mdb(tmp))
            self.assertEqual((tmp / "db.sqlite3").read_bytes(), b"current")
            self.assertEqual(len(list(tmp.iterdir())), 2)  # nothing left behind

    def test_install_keeps_a_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "db.sqlite3").write_bytes(b"")
            (tmp / "new").write_bytes(b"")
            repo = GameRepository(tmp / "db.sqlite3")
            repo.install(tmp / "new")
            repo.close()
            self.assertEqual({p.name for p in tmp.iterdir()}, {"db.sqlite3", "db.sqlite3.bak"})

    def test_missing_database_is_empty(self):
        repo = GameRepository(Path("does-not-exist.sqlite3"))
        self.assertEqual((repo.list_games(), list(repo.referenced_paths())), ([], []))
        self.assertFalse(Path("does-not-exist.sqlite3").exists())


if __name__ == "__main__":
    unittest.main()
