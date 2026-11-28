from agents import Agent, Runner
from state import AirlineContext
from tools import search_flights, get_flight_details, propose_booking, get_booking

MODEL = "gpt-4.1-mini"

airline_agent = Agent[AirlineContext](
    name="Airline Support Agent",
    model=MODEL,
    instructions="""
You are a friendly airline booking and support assistant for a mock airline.
Use tools to look up real information within this mock environment; never invent
flight availability or booking details.

Help users search flights and answer questions. When the user wants to book
and you know the flight and passenger name, call propose_booking. It does not
book: the application will ask the user to confirm and report the outcome.
After proposing, briefly summarize the flight, passenger, and price, and tell
the user the application will now ask them to confirm; do not ask for
confirmation yourself. The outcome arrives as an "Application notice" message:
treat it as authoritative. Never say a booking was made unless such a notice
reports a confirmed booking ID.

The mock inventory only contains flights on 2026-12-10. Be transparent when
a search returns no results.
""",
    tools=[search_flights, get_flight_details, propose_booking, get_booking],
)


async def run_turn(context: AirlineContext, session, user_message: str) -> str:
    result = await Runner.run(
        airline_agent, user_message, context=context, session=session
    )
    return result.final_output
