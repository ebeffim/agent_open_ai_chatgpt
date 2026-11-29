import re
from agents import (
    Agent,
    GuardrailFunctionOutput,
    RunContextWrapper,
    input_guardrail,
)
from state import AirlineContext
from tools import search_flights, get_flight_details, create_booking, get_booking

MODEL = "gpt-4.1-mini"

# 13-19 digits, optionally separated by spaces or dashes.
CARD_NUMBER = re.compile(r"\b(?:\d[ -]?){12,18}\d\b")


# PII handling: this guardrail only checks for card numbers, which this bot
# never needs. It's a local regex, not an LLM call, so checking the message
# doesn't send it anywhere. run_in_parallel=False blocks the message before
# it reaches the model; the default runs the check alongside the model call.
# Other places PII can leak, deliberately left out to keep the scaffold small:
# - Tracing is on by default and uploads model inputs/outputs and tool
#   args/results to OpenAI. Use RunConfig(trace_include_sensitive_data=False)
#   or OPENAI_AGENTS_DISABLE_TRACING=1.
# - The Responses API stores responses by default; ModelSettings(store=False).
# - Session history (conversations.db) keeps raw messages and tool results.
@input_guardrail(run_in_parallel=False)
def block_card_numbers(
    ctx: RunContextWrapper[AirlineContext], agent: Agent, user_input
) -> GuardrailFunctionOutput:
    text = user_input if isinstance(user_input, str) else str(user_input)
    return GuardrailFunctionOutput(
        output_info=None, tripwire_triggered=bool(CARD_NUMBER.search(text))
    )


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
