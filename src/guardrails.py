import re
from agents import (
    Agent,
    GuardrailFunctionOutput,
    RunContextWrapper,
    input_guardrail,
)
from state import AirlineContext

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
