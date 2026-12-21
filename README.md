# Agent Interview Scaffold

A deliberately small airline-support chatbot using the **OpenAI Agents SDK**.
It is a learning scaffold for interview practice, not a production booking system.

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

Use it as a reference, or as a starting point for building your own agent
(see `starter/`).

## Example

```text
$ python src/main.py alice
Airline assistant practice scaffold (user: alice). Type 'quit' to exit.

You: Any flights from Boston to San Francisco on Dec 10?
Assistant: I found three: BA101 at 08:00 ($420), BA102 at 12:30 ($510),
and BA103 at 18:00 ($390). Which one would you like?

You: BA103 for Alice Smith please

Confirm booking: flight BA103 departing 2026-12-10 18:00 for Alice Smith, $390? [y/N]: y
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
The mock inventory only has Boston (BOS) to San Francisco (SFO) flights on
2026-12-10.

## What to explore

All code is in `src/`; the `.db` files are created in the project root.

- `src/agent.py`: agent definition (instructions, tools, guardrails)
- `src/tools.py`: thin SDK function tools that delegate to the repository
- `src/guardrails.py`: input guardrail that blocks card numbers
- `src/repository.py`: SQLite storage for flights and bookings (system of record)
- `src/state.py`: per-session application context/state
- `src/main.py`: simple CLI, session, approvals, and state lifetime

Other folders:

- `starter/`: a generic template (in-memory data) for building a new agent
  from scratch; see `starter/README.md`.
- `mocks/`: practice builds made from `starter/` (a clinic and a fitness
  studio). These are rough, timed attempts, not polished code.

## Interview caveats

- Flight inventory and booking records are mock data in a local SQLite file.
- The booking tool uses the SDK's `needs_approval=True`: the run pauses before
  it executes, and the CLI asks the user to approve (y/N), so the model cannot
  book on its own.
- This is not a production design: there is no real authentication (the user
  ID is a command-line argument), idempotency, or payments, and local SQLite
  files stand in for a real booking backend and session store.

## License

MIT. See [LICENSE](LICENSE).
