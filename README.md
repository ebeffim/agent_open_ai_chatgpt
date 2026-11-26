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

Type `quit` to exit. The SDK's `SQLiteSession` persists conversation history
between turns (and CLI restarts). Mock business data is in-memory and resets
when the application exits.

## What to explore

- `agent.py`: agent definition and Runner invocation
- `tools.py`: mock business tools exposed as SDK function tools
- `state.py`: per-session application context/state
- `main.py`: simple CLI, session, and state lifetime

## Interview caveats

- Flight inventory and booking records are mock data held in memory.
- The booking tool has a confirmation argument. In a real system, confirmation
  should be enforced by application logic / an approval mechanism, not trusted
  to the model alone.
- This is not a production design: there is no database for business data,
  authentication, persistence, idempotency, concurrency control, or payments.
