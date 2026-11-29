from agents import Agent
from guardrails import block_card_numbers
from state import AirlineContext
from tools import search_flights, get_flight_details, create_booking, get_booking

MODEL = "gpt-4.1-mini"

airline_agent = Agent[AirlineContext](
    name="Airline Support Agent",
    model=MODEL,
    instructions="""
You are a friendly airline booking and support assistant for a mock airline.
Use tools to look up real information within this mock environment; never invent
flight availability or booking details.

Help users search flights and answer questions. When the user wants to book
and you know the flight and passenger name, call create_booking. The
application asks the user to approve the call before it runs, so do not ask
for confirmation yourself. If the user declines, the tool result says so.
Never say a booking was made unless create_booking returned a booking ID.

The mock inventory only contains flights on 2026-12-10. Be transparent when
a search returns no results.
""",
    tools=[search_flights, get_flight_details, create_booking, get_booking],
    input_guardrails=[block_card_numbers],
)
