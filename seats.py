"""Local seat inventory for a single 24-seat event."""
import argparse
from contextlib import closing
import sqlite3


def setup(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seat INTEGER NOT NULL CHECK (seat BETWEEN 1 AND 24),
            guest TEXT NOT NULL CHECK (length(trim(guest)) > 0),
            created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            cancelled TEXT
        );
        CREATE UNIQUE INDEX IF NOT EXISTS occupied
            ON bookings(seat) WHERE cancelled IS NULL;
    """)


def book(db, guest, seats):
    guest = guest.strip()
    if not guest or not seats or any(s not in range(1, 25) for s in seats):
        raise ValueError("Enter a guest name and seats from 1 to 24")
    with db:
        return [db.execute("INSERT INTO bookings(guest, seat) VALUES (?, ?)",
                           (guest, seat)).lastrowid for seat in seats]


def cancel(db, ticket):
    with db:
        cursor = db.execute("""UPDATE bookings SET cancelled = CURRENT_TIMESTAMP
                               WHERE id = ? AND cancelled IS NULL""", (ticket,))
        if not cursor.rowcount:
            raise ValueError("No active ticket with this ID")


def available(db):
    taken = {row[0] for row in db.execute("SELECT seat FROM bookings WHERE cancelled IS NULL")}
    return sorted(set(range(1, 25)) - taken)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default="event.db")
    actions = parser.add_subparsers(dest="action", required=True)
    reserve = actions.add_parser("book")
    reserve.add_argument("guest")
    reserve.add_argument("seats", type=int, nargs="+")
    actions.add_parser("cancel").add_argument("ticket", type=int)
    actions.add_parser("free")
    actions.add_parser("history")
    args = parser.parse_args()
    try:
        with closing(sqlite3.connect(args.db)) as db:
            setup(db)
            if args.action == "book":
                print("Ticket IDs", *book(db, args.guest, args.seats))
            elif args.action == "cancel":
                cancel(db, args.ticket)
                print("Cancelled ticket", args.ticket)
            elif args.action == "free":
                print("Available seats", *available(db))
            else:
                for row in db.execute("SELECT * FROM bookings ORDER BY id"):
                    print(*row, sep=" | ")
    except sqlite3.IntegrityError:
        parser.error("Seat already taken or repeated. Entire booking rolled back.")
    except (ValueError, OverflowError, sqlite3.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
