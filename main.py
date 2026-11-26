import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import SQLiteSession

import repository
from agent import run_turn
from state import AirlineContext

# Conversation history, kept separate from business data in airline.db.
SESSION_DB_PATH = Path(__file__).parent / "conversations.db"


async def main() -> None:
    load_dotenv()
    repository.init_db()
    context = AirlineContext()
    session = SQLiteSession("airline_interview_practice", SESSION_DB_PATH)

    print("Airline assistant practice scaffold. Type 'quit' to exit.")
    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in {"quit", "exit"}:
            break
        if not user_input:
            continue

        try:
            answer = await run_turn(context, session, user_input)
            print(f"Assistant: {answer}")
        except Exception as exc:
            print(f"Run failed: {exc}")


if __name__ == "__main__":
    asyncio.run(main())
