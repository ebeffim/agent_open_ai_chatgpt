from agents import RunContextWrapper, function_tool

import repository
from state import AirlineContext

# Tools are thin wrappers: business data lives in repository.py, not here.


@function_tool
def search_flights(
    ctx: RunContextWrapper[AirlineContext],
    origin: str,
    destination: str,
    departure_date: str,
) -> list[dict]:
    """Search mock flight inventory by airport codes and date (YYYY-MM-DD)."""
    matches = repository.search_flights(origin, destination, departure_date)
    ctx.context.last_search_results = matches
    return matches


@function_tool
def get_flight_details(
    ctx: RunContextWrapper[AirlineContext],
    flight_id: str,
) -> dict:
    """Get details for a flight by flight ID."""
    flight = repository.get_flight(flight_id)
    if flight is None:
        return {"error": f"Flight {flight_id} not found"}
    return flight


@function_tool
def create_booking(
    ctx: RunContextWrapper[AirlineContext],
    flight_id: str,
    passenger_name: str,
    user_confirmation: str,
) -> dict:
    """Create a mock reservation. Requires user_confirmation='CONFIRM' after user agrees."""
    if user_confirmation != "CONFIRM":
        return {"error": "Booking not created. Explicit confirmation is required."}
    # No idempotency key yet: a retried call would create a second booking.
    try:
        return repository.create_booking(flight_id, passenger_name)
    except ValueError as exc:
        return {"error": str(exc)}


@function_tool
def get_booking(
    ctx: RunContextWrapper[AirlineContext],
    booking_id: str,
) -> dict:
    """Look up a mock reservation by booking ID."""
    booking = repository.get_booking(booking_id)
    if booking is None:
        return {"error": "Booking not found"}
    return booking
