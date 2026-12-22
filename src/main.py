import asyncio
import json
import sys
import uuid
from collections.abc import Callable
from pathlib import Path
from dotenv import load_dotenv
from agents import InputGuardrailTripwireTriggered, Runner, SQLiteSession

import repository
from agent import airline_agent
from state import AirlineContext

# Conversation history, kept separate from business data in airline.db.
SESSION_DB_PATH = Path(__file__).resolve().parent.parent / "conversations.db"


def ask_approval(item) -> bool:
    """Confirmation is enforced here, by the application, not by the model."""
    args = json.loads(item.arguments or "{}")
    flight = repository.get_flight(args.get("flight_id", "")) or {}
    reply = input(
        f"\nConfirm booking: flight {args.get('flight_id')} departing {flight.get('departure')}"
        f" for {args.get('passenger_name')}, ${flight.get('price_usd')}? [y/N]: "
    )
    return reply.strip().lower() == "y"


async def run_turn(
    user_input: str,
    context: AirlineContext,
    session: SQLiteSession,
    approve: Callable[..., bool] = ask_approval,
) -> str:
    """Run one user message through the agent, handling any approvals.

    approve decides each pending call. The CLI asks the user; evals pass a stub.
    """
    result = await Runner.run(airline_agent, user_input, context=context, session=session)
    # The run pauses before any needs_approval tool executes. Approve or
    # reject each call, then resume from the saved state.
    while result.interruptions:
        state = result.to_state()
        for item in result.interruptions:
            if approve(item):
                state.approve(item)
            else:
                state.reject(item, rejection_message="The user declined. Nothing was booked.")
        result = await Runner.run(airline_agent, state, session=session)
    return result.final_output


async def main() -> None:
    load_dotenv()
    repository.init_db()
    # Stands in for an authenticated login: python src/main.py <user_id>
    if len(sys.argv) > 1:
        user_id = sys.argv[1]
    else:
        print("Usage: python src/main.py user_id. Please enter a valid user ID.")
        sys.exit(1)
    context = AirlineContext(user_id=user_id)
    # A new conversation per run, like opening a new chat. Bookings still
    # persist in airline.db; old history stays on disk but isn't sent again.
    session = SQLiteSession(f"user-{user_id}-{uuid.uuid4().hex[:8]}", SESSION_DB_PATH)

    print(f"Airline support agent (user: {user_id}). Type 'quit' to exit.")
    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in {"quit", "exit"}:
            break
        if not user_input:
            continue

        try:
            print(f"Assistant: {await run_turn(user_input, context, session)}")
        except InputGuardrailTripwireTriggered:
            # The SDK saves the message to the session before guardrails run,
            # so remove it or it would be replayed to the model on later turns.
            await session.pop_item()
            print("Assistant: Please don't share card numbers here. "
                  "Your message was not sent or saved.")
        except Exception as exc:
            print(f"Run failed: {exc}")


if __name__ == "__main__":
    asyncio.run(main())
