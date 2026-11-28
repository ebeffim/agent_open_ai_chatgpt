import asyncio
import sys
import uuid
from pathlib import Path
from dotenv import load_dotenv
from agents import InputGuardrailTripwireTriggered, Runner, SQLiteSession

import repository
from agent import airline_agent
from state import AirlineContext

# Conversation history, kept separate from business data in airline.db.
SESSION_DB_PATH = Path(__file__).parent / "conversations.db"


async def confirm_pending_booking(context: AirlineContext, session: SQLiteSession) -> None:
    """Confirmation is enforced here, by the application, not by the model."""
    pending = context.pending_booking
    context.pending_booking = None
    reply = input(
        f"\nConfirm booking: flight {pending['flight_id']} departing {pending['departure']}"
        f" for {pending['passenger_name']}, ${pending['price_usd']}? [y/N]: "
    ).strip().lower()

    if reply == "y":
        # No idempotency key yet: a retry here would create a second booking.
        try:
            booking = repository.create_booking(
                pending["flight_id"], pending["passenger_name"], context.user_id
            )
            notice = (f"Booking {booking['booking_id']} is confirmed for "
                      f"{booking['passenger_name']} on flight {pending['flight_id']}.")
        except ValueError as exc:
            notice = f"Booking failed: {exc}. Nothing was reserved."
    else:
        notice = "Booking cancelled. Nothing was reserved."

    print(f"Assistant: {notice}")
    # Record the outcome in history so the model knows about it on later turns.
    # A developer message carries the app's authority; an assistant message is
    # easily dismissed by the model as its own earlier text.
    await session.add_items([{"role": "developer", "content": f"Application notice: {notice}"}])


async def main() -> None:
    load_dotenv()
    repository.init_db()
    # Stands in for an authenticated login: python main.py <user_id>
    user_id = sys.argv[1] if len(sys.argv) > 1 else "demo-user"
    context = AirlineContext(user_id=user_id)
    # A new conversation per run, like opening a new chat. Bookings still
    # persist in airline.db; old history stays on disk but isn't sent again.
    session = SQLiteSession(f"user-{user_id}-{uuid.uuid4().hex[:8]}", SESSION_DB_PATH)

    print(f"Airline assistant practice scaffold (user: {user_id}). Type 'quit' to exit.")
    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in {"quit", "exit"}:
            break
        if not user_input:
            continue

        try:
            result = await Runner.run(
                airline_agent, user_input, context=context, session=session
            )
            print(f"Assistant: {result.final_output}")
            if context.pending_booking:
                await confirm_pending_booking(context, session)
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
