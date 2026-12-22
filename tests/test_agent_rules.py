"""Safety rules around the agent. No model calls, so no API key is needed."""
import pytest

from agent import airline_agent
from guardrails import CARD_NUMBER


@pytest.mark.parametrize("text", [
    "4111111111111111",
    "my card is 4111 1111 1111 1111",
    "4111-1111-1111-1111",
])
def test_card_numbers_are_detected(text):
    assert CARD_NUMBER.search(text)


@pytest.mark.parametrize("text", [
    "call me at 617-555-0100",
    "BA103-20270115 on 2027-01-15",
    "booking BK-3F9A21C4",
])
def test_ordinary_text_is_not_flagged(text):
    assert not CARD_NUMBER.search(text)


def test_only_booking_needs_approval():
    needs_approval = {tool.name for tool in airline_agent.tools if tool.needs_approval}
    assert needs_approval == {"create_booking"}
