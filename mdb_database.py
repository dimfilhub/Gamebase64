"""Build gbc64.sqlite3 from the GB64 Access database found in the sources folder."""
import fnmatch
import hashlib
import logging
import lzma
import sqlite3
import tempfile
import time
import zipfile
from contextlib import closing
from pathlib import Path

from access_parser import AccessParser
from access_parser import access_parser as _access
from access_parser.utils import TYPE_TEXT

from repository import GameRepository

# the database, or the GB64 setup program holding it; compared casefolded; loose, or in any folder
# of a source zip
TESTED_VERSION = "GameBase 64 v19 (GBC_v19.mdb)"  # shown to the user
DATABASE_URL = "https://gb64.com/downloads.php"
FILES_URL = "https://archive.org/details/gb64v19"  # games, screenshots and extras
PATTERNS = ("gbc*.mdb", "gb64v*.exe")
# SHA-256 of the .mdb releases checked value by value with tools/verify_mdb.py;
# when adding one, update TESTED_VERSION and the README
TESTED = {"32f4191a2520cb1fc759cf303c1ca81e7a165ca24bcbf2685fdfca9fd5f65e0d"}  # GBC_v19.mdb
TABLES = ("Games", "Years", "Publishers", "Developers", "Genres", "PGenres", "Programmers",
          "Artists", "Musicians", "Languages", "Licenses", "Crackers", "Extras")

# the library reports internal Access tables we never read; real failures are checked below
for _name in ("access_parser", "access_parser.utils"):
    logging.getLogger(_name).setLevel(logging.CRITICAL)


class DatabaseError(Exception):
    pass


def decode_compressed(data):
    """Jet4 compressed text: one byte per character, until a zero byte switches to UTF-16 and back."""
    out, i, wide = [], 0, False
    while i < len(data):
        if data[i] == 0:
            wide = not wide
            i += 1
        elif wide:
            out.append(data[i:i + 2])
            i += 2
        else:
            out.append(bytes((data[i], 0)))
            i += 1
    return b"".join(out).decode("utf-16-le", errors="replace")


# access-parser 0.0.6 (pinned) ignores the switches above and garbles e.g. curly quotes
_parse_type = _access.parse_type


def _parse_type_fixed(data_type, buffer, length=None, version=3, props=None):
    if data_type == TYPE_TEXT and version > 3 and buffer.startswith(b"\xff\xfe"):
        return decode_compressed(buffer[2:])
    return _parse_type(data_type, buffer, length, version, props)


_access.parse_type = _parse_type_fixed


def _is_mdb(name):
    name = name.rsplit("/", 1)[-1].casefold()
    return any(fnmatch.fnmatchcase(name, p) for p in PATTERNS)


def mdb_from_setup(exe):
    """The Access database inside the GB64 setup program (Inno Setup), which is never run:
    its files are one LZMA stream, joined end to end."""
    start = exe.find(b"zlb\x1a")
    if start < 0:
        raise DatabaseError("the setup program has an unknown format")
    props, dict_size = exe[start + 4], int.from_bytes(exe[start + 5:start + 9], "little")
    data = lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=[{
        "id": lzma.FILTER_LZMA1, "dict_size": dict_size,
        "lc": props % 9, "lp": props // 9 % 5, "pb": props // 45}]).decompress(exe[start + 9:])
    start = data.find(b"\0\1\0\0Standard Jet DB\0")
    if start < 0:
        raise DatabaseError("the setup program holds no database")
    end = start + 4096  # every later Jet4 page starts with its type (1-5) and a 1
    while data[end + 1:end + 2] == b"\1" and 1 <= data[end] <= 5:
        end += 4096
    return data[start:end]


def find_mdb(sources, skip=()):
    """(file, member) of the newest database in `sources`, or None; member is None for a loose file.
    `skip` names the file zips, which are large and never hold it."""
    sources = Path(sources)
    skip = {n.casefold() for n in skip}
    found = []
    for path in sources.iterdir() if sources.is_dir() else ():
        try:
            if _is_mdb(path.name):
                found.append((time.localtime(path.stat().st_mtime)[:6], path, None))
            elif path.suffix.casefold() == ".zip" and path.name.casefold() not in skip:
                with zipfile.ZipFile(path) as z:
                    found += [(i.date_time, path, i.filename) for i in z.infolist()
                              if _is_mdb(i.filename)]
        except (OSError, zipfile.BadZipFile):
            continue
    return max(found, key=lambda f: f[0])[1:] if found else None


def read_tables(mdb_path):
    """{table: (columns, rows)} for the tables the app uses."""
    parser = AccessParser(str(mdb_path))
    tables = {}
    for name in TABLES:
        data = parser.parse_table(name)
        if not data or len({len(v) for v in data.values()}) != 1:
            raise DatabaseError(f"table {name} is missing, empty or damaged")
        rows = list(zip(*data.values()))
        if any(isinstance(v, bytes) and v for row in rows for v in row):
            raise DatabaseError(f"table {name} has values that could not be read")
        tables[name] = (list(data), [["" if v == b"" else v for v in row] for row in rows])
    return tables


def _write(tables, db_path, sha):
    with closing(sqlite3.connect(db_path)) as db, db:
        for name, (columns, rows) in tables.items():
            first, *others = (f"[{c}]" for c in columns)  # the table's own id always comes first
            db.execute(f'CREATE TABLE "{name}" ({", ".join([f"{first} INTEGER PRIMARY KEY", *others])})')
            db.executemany(f'INSERT INTO "{name}" VALUES ({",".join("?" * len(columns))})', rows)
        db.execute("CREATE INDEX Extras_Game ON Extras (GA_Id)")
        db.execute("CREATE TABLE Source (sha256)")
        db.execute("INSERT INTO Source VALUES (?)", (sha,))


def _check(db_path):
    """Run every query the app uses, so a renamed table or column is rejected here."""
    with closing(GameRepository(db_path)) as repo:
        games = repo.list_games()
        if not games:
            raise DatabaseError("it holds no games")
        first = games[0].id
        repo.details(first), repo.extras(first), repo.front_boxscan_path(first)
        repo.file_to_run(first), repo.extra_file_to_run(first), next(repo.referenced_paths())


def installed_sha(db_path):
    """Checksum of the .mdb a database was built from; None if unknown."""
    if not Path(db_path).is_file():
        return None
    try:
        with closing(sqlite3.connect(db_path)) as db:
            return db.execute("SELECT sha256 FROM Source").fetchone()[0]
    except (sqlite3.Error, TypeError):
        return None


def convert_database(db_path, path, member):
    """Convert the database found by find_mdb into a new file next to `db_path`.
    Returns (new file for GameRepository.install, or None if already up to date; tested).
    Never touches the current database."""
    # same folder as the database, so that installing it is one atomic rename
    new = Path(f"{db_path}.new")
    try:
        if member is None:
            content = Path(path).read_bytes()
        else:
            with zipfile.ZipFile(path) as z:
                content = z.read(member)
        if str(member or path).casefold().endswith(".exe"):
            content = mdb_from_setup(content)
        sha = hashlib.sha256(content).hexdigest()
        if sha == installed_sha(db_path):
            return None, sha in TESTED
        new.unlink(missing_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            mdb = Path(tmp) / "source.mdb"
            mdb.write_bytes(content)
            _write(read_tables(mdb), new, sha)
        _check(new)
    except Exception as e:  # a damaged or unexpected file must not take the app down
        try:
            new.unlink(missing_ok=True)
        except OSError:
            pass  # overwritten by the next conversion
        if isinstance(e, DatabaseError):
            raise
        raise DatabaseError(str(e) or type(e).__name__) from e
    return new, sha in TESTED
