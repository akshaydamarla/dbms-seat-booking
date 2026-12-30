from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import sqlite3
from booking import connect, setup, reserve, INSERT


class Transactions(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.a, self.b = [connect(Path(tmp.name) / "lab.db") for _ in range(2)]
        self.addCleanup(self.a.close)
        self.addCleanup(self.b.close)
        setup(self.a)

    def test_isolation_and_busy(self):
        self.a.execute("BEGIN IMMEDIATE")
        self.a.execute(INSERT, ("AM", "A1", "S01"))
        self.assertEqual(self.b.execute("SELECT COUNT(*) FROM bookings").fetchone(), (0,))
        with self.assertRaises(sqlite3.OperationalError) as exc:
            reserve(self.b, [("AM", "A2", "S02")])
        self.assertEqual(exc.exception.sqlite_errorcode, sqlite3.SQLITE_BUSY)
        self.a.commit()
        reserve(self.b, [("AM", "A2", "S02")])

    def test_group_rollback(self):
        reserve(self.a, [("AM", "A1", "S01")])
        with self.assertRaises(sqlite3.IntegrityError):
            reserve(self.b, [("AM", "A2", "S03"), ("AM", "A1", "S02")])
        self.assertFalse(self.b.in_transaction)
        self.assertEqual(self.a.execute("SELECT seat FROM bookings").fetchall(), [("A1",)])

    def test_reuse_in_later_session(self):
        reserve(self.a, [("AM", "A1", "S01"), ("PM", "A1", "S01")])

    def test_unknown_seat_and_double_booking(self):
        reserve(self.a, [("AM", "A1", "S01")])
        for row in [("AM", "Z9", "S02"), ("AM", "B2", "S01")]:
            with self.assertRaises(sqlite3.IntegrityError):
                reserve(self.b, [row])
