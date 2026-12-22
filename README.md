# Airline Support Agent

A deliberately small airline-support chatbot using the **OpenAI Agents SDK**.
It is a learning project with mock data, not a production booking system.

## Why this repo

It shows how to structure a small tool-using agent so the important rules are
enforced by the application, not by the prompt:

- **Identity comes from trusted context, not the model.** The user ID lives in
  the run context and is never a tool parameter, so the model can't act as
  someone else.
- **Writes are gated by app-side approvals.** Booking uses the SDK's
  `needs_approval=True`; the run pauses and the CLI asks the user y/N.
- **State is kept separate.** Conversation history (SDK session), business data
  (flights and bookings), and per-run context are three different stores.
- **Behavior is measured.** Unit tests cover the business rules, and a small
  eval set checks what the model actually does in ten conversations.

Use it as a reference, or as a starting point for building your own agent.

## Example

```text
$ python src/main.py alice
Airline support agent (user: alice). Type 'quit' to exit.

You: Any flights from Boston to San Francisco on Jan 15?
Assistant: I found three: BA101 at 08:00 ($420), BA102 at 12:30 ($510),
and BA103 at 18:00 ($390). Which one would you like?

You: BA103 for Alice Smith please

Confirm booking: flight BA103-20270115 departing 2027-01-15 18:00 for Alice Smith, $390? [y/N]: y
Assistant: You're booked on BA103. Your booking ID is BK-3F9A21C4.
```

(Illustrative; the model's exact wording varies.)

## Setup (macOS)

```bash
git clone https://github.com/ebeffim/agent_open_ai_chatgpt.git
cd agent_open_ai_chatgpt
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Put your OpenAI API key in `.env`. The application loads it using `python-dotenv`.

## Run

```bash
python src/main.py alice    # runs as user "alice"
python src/main.py bob      # runs as user "bob", with separate bookings
```

The user ID argument is required and stands in for a login. Users can only
look up their own bookings. Each run starts a new conversation, like opening a
new chat.

Type `quit` to exit. Two local SQLite files are kept across CLI restarts:

- `conversations.db`: conversation history, via the SDK's `SQLiteSession`;
  each run writes a new session, and old ones are never sent to the model again
- `airline.db`: flights and bookings, seeded on first run

Delete `airline.db` to reset inventory and bookings; delete both to start fresh.
The mock inventory only has Boston (BOS) to San Francisco (SFO) flights on one
date, seven days after the database is seeded. Once that date arrives, the next
start adds flights for a new one.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

These cover the rules that must always hold: no overselling, users only see
their own bookings, card numbers are detected, and only booking needs approval.
They make no model calls, so they are free and need no API key.

## Evals

```bash
python evals/run_evals.py            # each case once
python evals/run_evals.py --runs 3   # repeat, to spot flaky behavior
```

Tests can't tell you whether the model picks the right tool or describes the
result honestly, so `evals/cases.py` holds ten short conversations to check
that. Each is graded on:

- **Actions:** which tools were called, and what is really in the database.
- **Reply text:** exact strings, such as a price or a booking ID.
- **A judge model:** only where wording varies too much for a text match, such
  as "makes clear that no booking was made".

Evals call the OpenAI API, so they need a key and cost a little. They use
temporary databases.

They already paid off: the first run showed the agent leaving out booking IDs
and asking "shall I go ahead?" on top of the app's own confirmation. Telling it
not to ask made that worse; telling it what to do next fixed it.

## What to explore

The app is in `src/`; the `.db` files are created in the project root.

- `src/agent.py`: agent definition (instructions, tools, guardrails)
- `src/tools.py`: thin SDK function tools that delegate to the repository
- `src/guardrails.py`: input guardrail that blocks card numbers
- `src/repository.py`: SQLite storage for flights and bookings (system of record)
- `src/state.py`: per-session application context/state
- `src/main.py`: simple CLI, session, approvals, and state lifetime
- `tests/`: unit tests, no model calls
- `evals/`: eval cases and the script that runs and grades them

## Limitations

- Flight inventory and booking records are mock data in a local SQLite file.
- The booking tool uses the SDK's `needs_approval=True`: the run pauses before
  it executes, and the CLI asks the user to approve (y/N), so the model cannot
  book on its own.
- This is not a production design: there is no real authentication (the user
  ID is a command-line argument), idempotency, or payments, and local SQLite
  files stand in for a real booking backend and session store.
- The eval set is small and was used to tune the instructions, so a perfect
  score means "no known failures", not "always right".

## License

MIT. See [LICENSE](LICENSE).
