"""A deterministic two-connection booking experiment in a temporary database."""
from pathlib import Path
from contextlib import closing
from tempfile import TemporaryDirectory
import sqlite3

INSERT = "INSERT INTO bookings(session_id, seat, student) VALUES (?, ?, ?)"


def connect(path):
    db = sqlite3.connect(path, timeout=0, isolation_level=None)
    db.execute("PRAGMA foreign_keys = ON")
    return db


def setup(db):
    for name in ("schema.sql", "seats.sql"):
        db.executescript(Path(__file__).with_name(name).read_text(encoding="utf8"))


def reserve(db, rows):
    """Commit the complete group or roll it back, including earlier successful rows."""
    db.execute("BEGIN IMMEDIATE")
    with db:
        db.executemany(INSERT, rows)


def demo(path):
    with closing(connect(path)) as alice, closing(connect(path)) as bob:
        setup(alice)
        alice.execute("BEGIN IMMEDIATE")
        alice.execute(INSERT, ("AM", "A1", "S01"))
        print("Visible to second connection before commit:",
              bob.execute("SELECT COUNT(*) FROM bookings").fetchone()[0])
        try:
            reserve(bob, [("AM", "A1", "S02")])
        except sqlite3.OperationalError as error:
            if error.sqlite_errorcode != sqlite3.SQLITE_BUSY:
                raise
            print("First attempt: writer busy")
        alice.commit()
        try:
            reserve(bob, [("AM", "A2", "S03"), ("AM", "A1", "S02")])
        except sqlite3.IntegrityError:
            print("Retry: A1 taken, rolling back the entire group")
        print("Committed rows:", bob.execute("SELECT * FROM bookings").fetchall())


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        demo(Path(folder) / "lab.db")
