# FlowPilot AI

**Turn unstructured messages into actionable, reviewable workflows.**

FlowPilot AI is a portfolio-grade workflow assistant built with Python and FastAPI. It analyzes incoming text, extracts candidate tasks, classifies urgency, applies configurable automation rules, and keeps consequential actions behind a human-approval step.

> **Honest-by-design:** without an OpenAI API key, FlowPilot runs in clearly labelled `rules` mode. When configured, it can use the OpenAI API and reports the active provider. Rule-based results are never presented as LLM output.

## Features

- **Text analysis** — classify incoming requests and identify urgency, category, and a concise summary.
- **Task extraction** — create candidate tasks with optional due dates and priorities.
- **Workflow rules** — deterministic rules can suggest actions based on priority and category.
- **Human approval** — suggestions are stored as pending; approval is explicit.
- **Persistent history** — SQLite-backed tasks and analyses.
- **API + web UI** — use the dashboard or the documented REST endpoints.
- **Works locally** — no API key required for demo/rules mode.

## Quick start

Requires Python 3.11+.

```bash
git clone https://github.com/inQss/FlowPilot-AI.git
cd FlowPilot-AI
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Interactive API docs are at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## OpenAI mode (optional)

Set `OPENAI_API_KEY` in `.env` and optionally `OPENAI_MODEL`. The app attempts an OpenAI-backed analysis when a key is present. If the provider is unavailable or returns an error, the request safely falls back to rules mode and the response identifies the provider actually used.

Never commit your real `.env` file or API key.

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health and active configuration |
| POST | `/api/analyze` | Analyze text and persist extracted tasks |
| GET | `/api/tasks` | List tasks |
| GET | `/api/tasks/{id}` | Retrieve one task |
| PATCH | `/api/tasks/{id}` | Update task fields |
| POST | `/api/tasks/{id}/approve` | Approve a pending suggestion |
| POST | `/api/tasks/{id}/reject` | Reject a pending suggestion |

Example:

```bash
curl -X POST http://127.0.0.1:8000/api/analyze \
  -H 'Content-Type: application/json' \
  -d '{"text":"Please send the revised quote to Anna by Friday. This is urgent."}'
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `APP_NAME` | `FlowPilot AI` | Application title |
| `DATABASE_URL` | `sqlite:///./flowpilot.db` | SQLAlchemy database URL |
| `OPENAI_API_KEY` | empty | Optional OpenAI API key |
| `OPENAI_MODEL` | `gpt-4o-mini` | Model used in OpenAI mode |

## Run with Docker

```bash
docker compose up --build
```

The service is exposed on port 8000. The compose setup persists the SQLite database in a named volume.

## Tests

```bash
pytest
```

## Architecture

See [docs/architecture.md](docs/architecture.md) for the request flow, data model, provider boundary, and approval design.

## Project status

This is an MVP intended to demonstrate API design, data persistence, workflow orchestration, provider abstraction, validation, and human-in-the-loop controls. It is not an autonomous agent and does not send emails, modify external systems, or execute irreversible actions.

## License

MIT — see [LICENSE](LICENSE).
