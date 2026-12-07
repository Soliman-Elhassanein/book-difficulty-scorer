"""The scored-book library: one SQLite file with a row per book and a row per section (chapter).

`books` holds every scored book, whatever its source ("local" for files on disk, "standard-ebooks" for
that catalogue): path, source, name, lang, stamp, calibration, score, then one column per dimension (dim_*),
raw measure (raw_*) and coverage point (cov_*). `sections` holds book_id, idx, title, words, score
and the section's raw measures (raw_*). A measure a language doesn't have is left empty (NULL).
Any other plain field a book or section carries (e.g. a Standard Ebooks link) gets its own column too,
and new measures from a future scorer version get their column added on first save.
"""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

GROUPS = {"dim_": "dims", "raw_": "raw", "cov_": "coverage"}  # column prefix -> key in the book dict
SECTION_GROUPS = {"raw_": "raw"}
KEYS = {"id", "book_id", "idx", "source"}  # table bookkeeping, not part of the book dict


def _connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript("""
        PRAGMA foreign_keys = ON;
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY, path TEXT UNIQUE NOT NULL, source TEXT NOT NULL DEFAULT 'local',
            name TEXT, lang TEXT, stamp TEXT, calibration TEXT, score REAL);
        CREATE TABLE IF NOT EXISTS sections (
            book_id INTEGER NOT NULL REFERENCES books(id) ON DELETE CASCADE, idx INTEGER NOT NULL,
            title TEXT, words INTEGER, score REAL, PRIMARY KEY (book_id, idx));
    """)
    if "source" not in _columns(db, "books"):  # a library.db from before sources were added
        db.execute("ALTER TABLE books ADD COLUMN source TEXT NOT NULL DEFAULT 'local'")
    return db


def _columns(db: sqlite3.Connection, table: str) -> list[str]:
    return [r["name"] for r in db.execute(f"PRAGMA table_info({table})")]


def _add_columns(db: sqlite3.Connection, table: str, wanted) -> None:
    for col in sorted(set(wanted) - set(_columns(db, table))):
        db.execute(f'ALTER TABLE {table} ADD COLUMN "{col}"')  # no type: ints stay ints, floats stay floats


def _flat(book: dict, groups: dict) -> dict:
    row = {k: v for k, v in book.items() if k not in groups.values() and k != "sections"}
    for prefix, key in groups.items():
        row.update({f"{prefix}{k}": v for k, v in book.get(key, {}).items()})
    return row


def _nested(row: sqlite3.Row, groups: dict) -> dict:
    cols = row.keys()  # iterating a Row gives its values, not its column names
    plain = [c for c in cols if c not in KEYS and not c.startswith(tuple(groups))]
    out = {c: row[c] for c in plain if row[c] is not None}
    for prefix, key in groups.items():
        out[key] = {c[len(prefix):]: row[c] for c in cols if c.startswith(prefix) and row[c] is not None}
    return out


def _upsert(db: sqlite3.Connection, book: dict, source: str) -> None:
    row = {**_flat(book, GROUPS), "source": source}
    _add_columns(db, "books", row)
    # the book's own fields, plus every measure column so a dropped measure becomes NULL; other columns
    # (genres and ratings added by catalogs.py) are left as they are
    cols = [c for c in _columns(db, "books") if c in row or c.startswith(tuple(GROUPS))]
    names = ", ".join(f'"{c}"' for c in cols)
    db.execute(f"INSERT INTO books ({names}) VALUES ({', '.join('?' * len(cols))}) "
               f"ON CONFLICT(path) DO UPDATE SET {', '.join(f'"{c}" = excluded."{c}"' for c in cols if c != 'path')}",
               [row.get(c) for c in cols])
    book_id = db.execute("SELECT id FROM books WHERE path = ?", (book["path"],)).fetchone()["id"]
    db.execute("DELETE FROM sections WHERE book_id = ?", (book_id,))
    rows = [{"book_id": book_id, "idx": i, **_flat(s, SECTION_GROUPS)}
            for i, s in enumerate(book.get("sections", []))]
    _add_columns(db, "sections", {c for r in rows for c in r})
    for r in rows:
        db.execute(f"INSERT INTO sections ({', '.join(f'"{c}"' for c in r)}) VALUES ({', '.join('?' * len(r))})",
                   list(r.values()))


def load(path: Path, source: str = "local") -> dict:
    """{book path: book dict} for one source, the same shape the scorer produces.

    On first use, a library.json next to it (the old format) is moved in as local books.
    """
    old = path.with_suffix(".json")
    if source == "local" and not path.exists() and old.exists():
        save_all(path, json.loads(old.read_text(encoding="utf-8")).values())
    if not path.exists():
        return {}
    with closing(_connect(path)) as db:
        sections: dict[int, list] = {}
        for r in db.execute("SELECT s.* FROM sections s JOIN books b ON b.id = s.book_id "
                            "WHERE b.source = ? ORDER BY s.book_id, s.idx", (source,)):
            sections.setdefault(r["book_id"], []).append(_nested(r, SECTION_GROUPS))
        library = {}
        for r in db.execute("SELECT * FROM books WHERE source = ? ORDER BY id", (source,)):
            book = _nested(r, GROUPS)
            book["sections"] = sections.get(r["id"], [])
            library[book["path"]] = book
        return library


def save(path: Path, book: dict, source: str = "local") -> None:
    """Add or replace one book (and its sections)."""
    save_all(path, [book], source)


def save_all(path: Path, books, source: str = "local") -> None:
    with closing(_connect(path)) as db, db:
        for book in books:
            _upsert(db, book, source)
