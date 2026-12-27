# Architecture

## Request lifecycle

1. The dashboard sends a message to `POST /api/analyze`.
2. The provider adapter attempts OpenAI only when an API key is configured.
3. If no key is configured or the provider fails, deterministic rules analyze the message. The response records the provider actually used.
4. The analysis and extracted task candidates are persisted in SQLite.
5. Every task starts as `pending`. A person can approve or reject it.
6. Workflow rules return suggestions only. They do not execute external side effects.

## Modules

- `app/main.py` — FastAPI routes and application lifecycle.
- `app/services/analyzer.py` — deterministic text classification and extraction.
- `app/services/llm.py` — optional OpenAI provider boundary and output normalization.
- `app/services/workflow.py` — pure rule evaluation.
- `app/models.py` — SQLAlchemy persistence models.
- `app/schemas.py` — request validation and response contracts.

## Design decisions

- Human-in-the-loop: generated tasks are pending until explicit approval.
- Provider transparency: each analysis and task records `rules` or `openai`.
- Safe fallback: provider errors do not prevent rules-based demo mode from working.
- No hidden actions: rule evaluation produces suggestions, never external calls.

## MVP limitations

The deterministic extractor is keyword-based. Date parsing supports relative today/tomorrow terms and ISO dates. OpenAI output is a suggestion and must be reviewed. Authentication, multi-user isolation, background jobs, audit-grade event history, and external integrations are outside this MVP.
