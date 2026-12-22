"""Business rules in repository.py. No model calls, so no API key is needed."""
from datetime import date, timedelta

import pytest

import repository


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Give every test its own new database, never the real airline.db."""
    monkeypatch.setattr(repository, "DB_PATH", tmp_path / "test.db")
    repository.init_db()


def test_flight_date_is_still_ahead():
    """Fails a month before the demo flights depart: move FLIGHT_DATE forward."""
    assert date.fromisoformat(repository.FLIGHT_DATE) > date.today() + timedelta(days=30)


def test_flights_are_seeded():
    assert len(repository.search_flights("bos", "sfo", repository.FLIGHT_DATE)) == 3


def test_restart_keeps_existing_flights():
    repository.create_booking("BA103", "Alice Smith", "alice")
    repository.init_db()
    assert repository.get_flight("BA103")["seats_available"] == 1


def test_cannot_sell_more_seats_than_exist():
    ba103 = "BA103"  # has 2 seats
    repository.create_booking(ba103, "Alice Smith", "alice")
    repository.create_booking(ba103, "Bob Jones", "bob")
    with pytest.raises(ValueError, match="No seats available"):
        repository.create_booking(ba103, "Carol White", "carol")
    assert repository.get_flight(ba103)["seats_available"] == 0


def test_booking_unknown_flight_fails():
    with pytest.raises(ValueError, match="not found"):
        repository.create_booking("NOPE", "Alice Smith", "alice")


def test_users_only_see_their_own_bookings():
    booking_id = repository.create_booking("BA101", "Alice Smith", "alice")["booking_id"]
    assert repository.get_booking(booking_id, "alice")["passenger_name"] == "Alice Smith"
    assert repository.get_booking(booking_id, "bob") is None
