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
python main.py
```

Type `quit` to exit. Two local SQLite files persist across CLI restarts:

- `conversations.db`: conversation history, via the SDK's `SQLiteSession`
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
- The booking tool has a confirmation argument. In a real system, confirmation
  should be enforced by application logic / an approval mechanism, not trusted
  to the model alone.
- This is not a production design: there is no authentication, idempotency,
  or payments, and local SQLite files stand in for a real booking backend and
  session store.
