import sqlite3
import uuid
from contextlib import closing
from pathlib import Path
from typing import Any

# Business data (system of record) lives here, separate from conversation history.
# Delete this file to reset inventory and bookings.
# Databases live in the project root, next to src/.
DB_PATH = Path(__file__).resolve().parent.parent / "airline.db"

# The only date with flights. Far enough ahead that the demo stays current;
# tests fail once it is close to passing, as a reminder to move it.
FLIGHT_DATE = "2028-06-15"

# Seed inventory, inserted only when the flights table is empty.
SEED_FLIGHTS = [
    ("BA101", "BOS", "SFO", f"{FLIGHT_DATE} 08:00", f"{FLIGHT_DATE} 11:45", 420, 5),
    ("BA102", "BOS", "SFO", f"{FLIGHT_DATE} 12:30", f"{FLIGHT_DATE} 16:15", 510, 3),
    ("BA103", "BOS", "SFO", f"{FLIGHT_DATE} 18:00", f"{FLIGHT_DATE} 21:45", 390, 2),
]


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with closing(_connect()) as conn, conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS flights (
                flight_id TEXT PRIMARY KEY,
                origin TEXT NOT NULL,
                destination TEXT NOT NULL,
                departure TEXT NOT NULL,
                arrival TEXT NOT NULL,
                price_usd INTEGER NOT NULL,
                seats_available INTEGER NOT NULL CHECK (seats_available >= 0)
            );
            CREATE TABLE IF NOT EXISTS bookings (
                booking_id TEXT PRIMARY KEY,
                flight_id TEXT NOT NULL REFERENCES flights(flight_id),
                passenger_name TEXT NOT NULL,
                status TEXT NOT NULL,
                user_id TEXT NOT NULL
            );
        """)
        if conn.execute("SELECT COUNT(*) FROM flights").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO flights VALUES (?, ?, ?, ?, ?, ?, ?)", SEED_FLIGHTS
            )


def search_flights(origin: str, destination: str, departure_date: str) -> list[dict[str, Any]]:
    with closing(_connect()) as conn:
        rows = conn.execute(
            """SELECT * FROM flights
               WHERE origin = ? AND destination = ? AND departure LIKE ?
               ORDER BY departure""",
            (origin.upper(), destination.upper(), f"{departure_date}%"),
        ).fetchall()
    return [dict(row) for row in rows]


def get_flight(flight_id: str) -> dict[str, Any] | None:
    with closing(_connect()) as conn:
        row = conn.execute(
            "SELECT * FROM flights WHERE flight_id = ?", (flight_id,)
        ).fetchone()
    return dict(row) if row else None


def create_booking(flight_id: str, passenger_name: str, user_id: str) -> dict[str, Any]:
    """Atomically take a seat and record the booking. Raises ValueError on failure."""
    booking_id = f"BK-{uuid.uuid4().hex[:8].upper()}"
    with closing(_connect()) as conn, conn:
        # Conditional decrement: the WHERE clause prevents overselling the last seat.
        taken = conn.execute(
            """UPDATE flights SET seats_available = seats_available - 1
               WHERE flight_id = ? AND seats_available > 0""",
            (flight_id,),
        ).rowcount
        if taken == 0:
            exists = conn.execute(
                "SELECT 1 FROM flights WHERE flight_id = ?", (flight_id,)
            ).fetchone()
            raise ValueError("No seats available" if exists else f"Flight {flight_id} not found")
        conn.execute(
            """INSERT INTO bookings (booking_id, flight_id, passenger_name, status, user_id)
               VALUES (?, ?, ?, 'CONFIRMED', ?)""",
            (booking_id, flight_id, passenger_name, user_id),
        )
    return get_booking(booking_id, user_id)


def get_booking(booking_id: str, user_id: str) -> dict[str, Any] | None:
    """Return the booking only if it belongs to user_id."""
    with closing(_connect()) as conn:
        row = conn.execute(
            "SELECT * FROM bookings WHERE booking_id = ? AND user_id = ?",
            (booking_id, user_id),
        ).fetchone()
    if row is None:
        return None
    booking = dict(row)
    booking.pop("user_id")
    booking["flight"] = get_flight(booking.pop("flight_id"))
    return booking
