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
def propose_booking(
    ctx: RunContextWrapper[AirlineContext],
    flight_id: str,
    passenger_name: str,
) -> dict:
    """Propose a reservation. This does not book: the application then asks the user to confirm."""
    flight = repository.get_flight(flight_id)
    if flight is None:
        return {"error": f"Flight {flight_id} not found"}
    if flight["seats_available"] <= 0:
        return {"error": "No seats available"}
    # The model can only propose; main.py books after the user confirms.
    ctx.context.pending_booking = {
        "flight_id": flight_id,
        "passenger_name": passenger_name,
        "departure": flight["departure"],
        "price_usd": flight["price_usd"],
    }
    return {"status": "AWAITING_USER_CONFIRMATION", **ctx.context.pending_booking}


@function_tool
def get_booking(
    ctx: RunContextWrapper[AirlineContext],
    booking_id: str,
) -> dict:
    """Look up one of the current user's reservations by booking ID."""
    booking = repository.get_booking(booking_id, ctx.context.user_id)
    if booking is None:
        # Same answer for "doesn't exist" and "not yours", so IDs can't be probed.
        return {"error": "Booking not found"}
    return booking
