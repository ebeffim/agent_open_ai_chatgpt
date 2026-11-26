from agents import Agent, Runner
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

Help users search flights and answer questions. Before booking, summarize the
flight and passenger name, and ask the user for explicit confirmation. Only call
create_booking after the user explicitly confirms. When calling create_booking,
use user_confirmation='CONFIRM' only if the user has explicitly confirmed in
the conversation. Report the tool's returned result accurately.

The mock inventory only contains flights on 2026-12-10. Be transparent when
a search returns no results. Do not claim a reservation was made unless the
booking tool confirms success.
""",
    tools=[search_flights, get_flight_details, create_booking, get_booking],
)


async def run_turn(context: AirlineContext, session, user_message: str) -> str:
    result = await Runner.run(
        airline_agent, user_message, context=context, session=session
    )
    return result.final_output
