# SeatLedger

Manage a 24-seat event from the terminal. A group either gets every requested seat or the whole transaction rolls back.

## Quick start

Use Python 3.10+ with SQLite support. Run these commands in a fresh directory containing seats.py.

~~~sh
python seats.py book Sam 3 4
python seats.py free
python seats.py cancel 1
python seats.py history
python -m unittest
~~~

Cancellation uses the **ticket ID** printed at booking time. A previously cancelled ticket cannot release a new guest’s seat. History columns are ticket ID, seat, guest, creation time and cancellation time in UTC.

## Storage

The default database is event.db. Choose another event with `python seats.py --db gala.db free`. A partial unique index enforces one active booking per seat. Cancelled rows remain available for auditing.

This is a local teaching project. Names are stored in plain text. Use fictional guest names and keep the database private.
