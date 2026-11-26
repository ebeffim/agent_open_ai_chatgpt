import asyncio
from dotenv import load_dotenv
from agents import SQLiteSession

from agent import run_turn
from state import AirlineContext


async def main() -> None:
    load_dotenv()
    context = AirlineContext()
    session = SQLiteSession("airline_interview_practice")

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
