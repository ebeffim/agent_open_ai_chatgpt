"""Business rules in repository.py. No model calls, so no API key is needed."""
from datetime import date, timedelta

import pytest

import repository


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Give every test its own new database, never the real airline.db."""
    monkeypatch.setattr(repository, "DB_PATH", tmp_path / "test.db")
    repository.init_db()


def flight_id(number: str) -> str:
    """Turn a flight number into the ID seeded for the upcoming date."""
    return f"{number}-{repository.upcoming_dates()[0].replace('-', '')}"


def test_flights_are_seeded_in_the_future():
    expected = date.today() + timedelta(days=repository.SEED_DAYS_AHEAD)
    assert repository.upcoming_dates() == [str(expected)]
    assert len(repository.search_flights("bos", "sfo", str(expected))) == 3


def test_restart_keeps_existing_flights():
    repository.create_booking(flight_id("BA103"), "Alice Smith", "alice")
    repository.init_db()
    assert repository.get_flight(flight_id("BA103"))["seats_available"] == 1


def test_new_flights_are_added_once_the_old_ones_depart(tmp_path, monkeypatch):
    monkeypatch.setattr(repository, "DB_PATH", tmp_path / "old.db")
    monkeypatch.setattr(repository, "SEED_DAYS_AHEAD", -1)
    repository.init_db()
    assert repository.upcoming_dates() == []

    monkeypatch.setattr(repository, "SEED_DAYS_AHEAD", 7)
    repository.init_db()
    assert repository.upcoming_dates() == [str(date.today() + timedelta(days=7))]


def test_cannot_sell_more_seats_than_exist():
    ba103 = flight_id("BA103")  # has 2 seats
    repository.create_booking(ba103, "Alice Smith", "alice")
    repository.create_booking(ba103, "Bob Jones", "bob")
    with pytest.raises(ValueError, match="No seats available"):
        repository.create_booking(ba103, "Carol White", "carol")
    assert repository.get_flight(ba103)["seats_available"] == 0


def test_booking_unknown_flight_fails():
    with pytest.raises(ValueError, match="not found"):
        repository.create_booking("NOPE", "Alice Smith", "alice")


def test_users_only_see_their_own_bookings():
    booking_id = repository.create_booking(flight_id("BA101"), "Alice Smith", "alice")["booking_id"]
    assert repository.get_booking(booking_id, "alice")["passenger_name"] == "Alice Smith"
    assert repository.get_booking(booking_id, "bob") is None
