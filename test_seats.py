import sqlite3
import unittest
from seats import setup, book, cancel, available


class Tickets(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        setup(self.db)

    def test_rollback(self):
        book(self.db, "A", [4])
        with self.assertRaises(sqlite3.IntegrityError):
            book(self.db, "B", [1, 4])
        self.assertIn(1, available(self.db))
        self.assertNotIn(4, available(self.db))

    def test_duplicate(self):
        with self.assertRaises(sqlite3.IntegrityError):
            book(self.db, "A", [2, 2])
        self.assertEqual(len(available(self.db)), 24)

    def test_rebook(self):
        ticket, = book(self.db, "A", [24])
        cancel(self.db, ticket)
        book(self.db, "B", [24])
        with self.assertRaises(ValueError):
            cancel(self.db, ticket)
        self.assertNotIn(24, available(self.db))

    def test_validation(self):
        for guest, seats in [(" ", [1]), ("A", [0]), ("A", [25]), ("A", [])]:
            with self.assertRaises(ValueError):
                book(self.db, guest, seats)
