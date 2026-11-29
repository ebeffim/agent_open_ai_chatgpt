# Agent Interview Scaffold

A deliberately small airline-support chatbot using the **OpenAI Agents SDK**.
It is a learning scaffold for interview practice, not a production booking system.

## Setup (macOS)

```bash
cd agent_interview_scaffold
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Put your API key in `.env`. The application loads it using `python-dotenv`.

## Run

```bash
python main.py          # runs as user "demo-user"
python main.py alice    # runs as user "alice", with separate bookings
```

The optional user ID stands in for a login. Users can only look up their own
bookings. Each run starts a new conversation, like opening a new chat.

Type `quit` to exit. Two local SQLite files are kept across CLI restarts:

- `conversations.db`: conversation history, via the SDK's `SQLiteSession`;
  each run writes a new session, and old ones are never sent to the model again
- `airline.db`: flights and bookings, seeded on first run

Delete `airline.db` to reset inventory and bookings; delete both to start fresh.

## What to explore

- `agent.py`: agent definition and Runner invocation
- `tools.py`: thin SDK function tools that delegate to the repository
- `repository.py`: SQLite storage for flights and bookings (system of record)
- `state.py`: per-session application context/state
- `main.py`: simple CLI, session, and state lifetime

## Interview caveats

- Flight inventory and booking records are mock data in a local SQLite file.
- The booking tool uses the SDK's `needs_approval=True`: the run pauses before
  it executes, and the CLI asks the user to approve (y/N), so the model cannot
  book on its own.
- This is not a production design: there is no real authentication (the user
  ID is a command-line argument), idempotency, or payments, and local SQLite
  files stand in for a real booking backend and session store.
