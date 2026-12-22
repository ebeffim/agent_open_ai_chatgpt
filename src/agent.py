from datetime import date

from agents import Agent, RunContextWrapper

import repository
from guardrails import block_card_numbers
from state import AirlineContext
from tools import search_flights, get_flight_details, create_booking, get_booking

MODEL = "gpt-4.1-mini"


def instructions(ctx: RunContextWrapper[AirlineContext], agent: Agent[AirlineContext]) -> str:
    """Built on each run, because today's date and the flight dates change."""
    return f"""
You are a friendly airline booking and support assistant for a mock airline.
Use tools to look up real information within this mock environment; never invent
flight availability or booking details.

Help users search flights and answer questions.

Booking:
- When the user asks to book and you know the flight and passenger name, your
  next step is to call create_booking, in the same turn. Their request is all
  you need. Calling it is safe: it opens the application's own confirmation
  prompt, and nothing is booked until the user accepts there.
- If the flight or passenger name is missing, ask for it.
- After a successful booking, tell the user the booking ID.
- If the user declined, or create_booking returned no booking ID, say that
  nothing was booked.

Today is {date.today()}. The mock inventory only contains flights on these
dates: {", ".join(repository.upcoming_dates())}. Be transparent when a search
returns no results.
"""


airline_agent = Agent[AirlineContext](
    name="Airline Support Agent",
    model=MODEL,
    instructions=instructions,
    tools=[search_flights, get_flight_details, create_booking, get_booking],
    input_guardrails=[block_card_numbers],
)
