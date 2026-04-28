# QLEAP

QLEAP is an AI-powered customer support and product intelligence platform built as a stronger extension of Gleap. It unifies support operations, bug triage, feedback management, roadmap planning, public self-service content, and SmartFix AI analysis.

## Workspace

- `apps/api`: Python FastAPI backend with PostgreSQL and Groq-backed SmartFix AI
- `apps/web-app`: main operator console
- `apps/portal`: public help portal
- `apps/widget`: embeddable intake/widget preview

## Setup

1. Install frontend dependencies:
   - `npm.cmd install`
2. Install backend dependencies:
   - `python -m pip install -e apps/api`
3. Ensure PostgreSQL is running and the `qleap` database exists.
4. Initialize schema and seed data:
   - `npm.cmd run db:setup`
5. Build the frontend surfaces:
   - `npm.cmd run build:web`
   - `npm.cmd run build:portal`
   - `npm.cmd run build:widget`
6. Start the full project:
   - `npm.cmd run start:qleap`

## Stable URLs

- Main app: `http://127.0.0.1:9010/`
- Public portal: `http://127.0.0.1:9010/portal/`
- Widget preview: `http://127.0.0.1:9010/widget/`
- API health: `http://127.0.0.1:9010/api/health`

## Login

- Email: `admin@qleap.local`
- Password: `PAVI2625`

## Checks

- `npm.cmd run test:api`
- `npm.cmd run check:functional`
- `npm.cmd run check:security`
- `npm.cmd run check:performance`

## Deployment

Provide real secrets through environment variables before production deployment:

- `QLEAP_JWT_SECRET`
- `QLEAP_ADMIN_PASSWORD`
- `QLEAP_GROQ_API_KEY` if live AI responses are required
- `POSTGRES_PASSWORD`

Containerized deployment:

```powershell
docker compose up --build
```

## Stop

- `npm.cmd run stop:qleap`
