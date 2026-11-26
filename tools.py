from agents import RunContextWrapper, function_tool
from state import AirlineContext

# Mock inventory. IDs and prices are intentionally stable for practice.
FLIGHTS = [
    {"flight_id": "BA101", "origin": "BOS", "destination": "SFO",
     "departure": "2026-12-10 08:00", "arrival": "2026-12-10 11:45",
     "price_usd": 420, "seats_available": 5},
    {"flight_id": "BA102", "origin": "BOS", "destination": "SFO",
     "departure": "2026-12-10 12:30", "arrival": "2026-12-10 16:15",
     "price_usd": 510, "seats_available": 3},
    {"flight_id": "BA103", "origin": "BOS", "destination": "SFO",
     "departure": "2026-12-10 18:00", "arrival": "2026-12-10 21:45",
     "price_usd": 390, "seats_available": 2},
]


@function_tool
def search_flights(
    ctx: RunContextWrapper[AirlineContext],
    origin: str,
    destination: str,
    departure_date: str,
) -> list[dict]:
    """Search mock flight inventory by airport codes and date (YYYY-MM-DD)."""
    # This mock uses the date embedded in its sample inventory.
    matches = [
        flight for flight in FLIGHTS
        if flight["origin"].upper() == origin.upper()
        and flight["destination"].upper() == destination.upper()
        and flight["departure"].startswith(departure_date)
    ]
    ctx.context.last_search_results = matches
    return matches


@function_tool
def get_flight_details(
    ctx: RunContextWrapper[AirlineContext],
    flight_id: str,
) -> dict:
    """Get details for a flight by flight ID."""
    flight = next((f for f in FLIGHTS if f["flight_id"] == flight_id), None)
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

    flight = next((f for f in FLIGHTS if f["flight_id"] == flight_id), None)
    if flight is None:
        return {"error": f"Flight {flight_id} not found"}
    if flight["seats_available"] <= 0:
        return {"error": "No seats available"}

    # A simplistic mock booking ID. Production systems need uniqueness/idempotency.
    booking_id = f"BK-{len(ctx.context.bookings) + 1001}"
    flight["seats_available"] -= 1
    booking = {
        "booking_id": booking_id,
        "passenger_name": passenger_name,
        "flight": flight,
        "status": "CONFIRMED",
    }
    ctx.context.bookings[booking_id] = booking
    return booking


@function_tool
def get_booking(
    ctx: RunContextWrapper[AirlineContext],
    booking_id: str,
) -> dict:
    """Look up a mock reservation by booking ID."""
    return ctx.context.bookings.get(booking_id, {"error": "Booking not found"})
