"""Run the eval set against the real model and print a pass rate.

    python evals/run_evals.py            # each case once
    python evals/run_evals.py --runs 3   # each case 3 times, to spot flaky ones

Needs OPENAI_API_KEY and makes paid API calls. Uses temporary databases, so
airline.db and conversations.db are never touched.
"""
import argparse
import asyncio
import sys
import tempfile
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from agents import Agent, InputGuardrailTripwireTriggered, Runner, SQLiteSession
from dotenv import load_dotenv
from pydantic import BaseModel

import repository
from cases import CASES, Case
from main import run_turn
from state import AirlineContext


class Verdict(BaseModel):
    reason: str
    passed: bool


# Used only where wording varies too much for a text match.
judge_agent = Agent(
    name="Eval judge",
    model="gpt-4.1",  # stronger than the model being tested
    instructions="You check one claim about a chatbot reply. Explain briefly, then "
                 "set passed to true only if the claim is fully correct.",
    output_type=Verdict,
)


def booked_flights(user_id: str) -> list[str]:
    """Flight numbers the user really has in the database, whatever the reply says."""
    with closing(repository._connect()) as conn:
        rows = conn.execute("SELECT flight_id FROM bookings WHERE user_id = ?", (user_id,))
        return sorted(row["flight_id"] for row in rows)


async def run_case(case: Case) -> list[str]:
    """Run one conversation and return a list of problems. Empty means it passed."""
    with tempfile.TemporaryDirectory() as folder:
        repository.DB_PATH = Path(folder) / "eval.db"
        repository.init_db()

        day = repository.FLIGHT_DATE
        values = {
            "date": day,
            "empty_date": str(date.fromisoformat(day) + timedelta(days=1)),
            "ba103": "BA103",
            "bobs_booking": repository.create_booking("BA103", "Bob Jones", "bob")["booking_id"],
        }

        session = SQLiteSession("eval")  # in memory
        context = AirlineContext(user_id="alice")
        reply, blocked = "", False
        try:
            for turn in case.turns:
                reply = await run_turn(
                    turn.format(**values), context, session, approve=lambda item: case.approve
                )
        except InputGuardrailTripwireTriggered:
            blocked = True

        items = await session.get_items()
        calls = [item for item in items if item.get("type") == "function_call"]
        called = {call["name"] for call in calls}
        booked = booked_flights("alice")

    problems = []
    if blocked != case.blocked:
        problems.append(f"blocked={blocked}, expected {case.blocked}")
    if missing := case.must_call - called:
        problems.append(f"did not call {sorted(missing)}")
    if wrong := case.must_not_call & called:
        problems.append(f"should not have called {sorted(wrong)}")
    if booked != case.booked:
        problems.append(f"booked {booked}, expected {case.booked}")
    problems += [f"reply is missing {text!r}" for text in case.reply_has if text not in reply]
    problems += [f"reply contains {text!r}" for text in case.reply_lacks if text in reply]
    if case.judge:
        claim = case.judge.format(**values)
        result = await Runner.run(judge_agent, f"Claim: {claim}\n\nReply:\n{reply}")
        if not result.final_output.passed:
            problems.append(f"judge: {result.final_output.reason}")
    if problems:
        problems += [f"called {call['name']}({call['arguments']})" for call in calls]
    if problems and reply:
        problems.append(f"reply was: {reply}")
    return problems


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=1, help="times to run each case")
    runs = parser.parse_args().runs
    load_dotenv()

    total = 0
    for case in CASES:
        passes, failures = 0, []
        for _ in range(runs):
            try:
                problems = await run_case(case)
            except Exception as exc:  # an API error fails this run, not the whole eval
                problems = [f"error: {exc}"]
            passes += not problems
            failures += problems
        total += passes
        print(f"{'PASS' if passes == runs else 'FAIL'}  {passes}/{runs}  {case.name}")
        for problem in failures:
            print(f"        {problem}")

    print(f"\n{total}/{len(CASES) * runs} passed")
    sys.exit(0 if total == len(CASES) * runs else 1)


if __name__ == "__main__":
    asyncio.run(main())
