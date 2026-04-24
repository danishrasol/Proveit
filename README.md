# ProveIt API

FastAPI backend for a 14-day cold outreach validator with PostgreSQL, Gmail OAuth/send, Anthropic Claude email generation, JWT auth, and a 6-hour sync loop for replies (plus lightweight open tracking via a 1x1 pixel).

## Setup

1. Copy `.env.example` to `.env` and fill values (Supabase Postgres connection string works as `DATABASE_URL`, and set `ANTHROPIC_API_KEY` for email generation).
2. Install deps: `pip install -r requirements.txt`
3. Run migrations: `alembic upgrade head`
4. Start API: `uvicorn app.main:app --reload`

## Gmail OAuth

- Authorized redirect URI must match `APP_BASE_URL/gmail/callback` (Google Cloud Console).
- Flow: `POST /gmail/auth` (Bearer JWT) -> open returned `auth_url` -> Google redirects to `GET /gmail/callback?code=...&state=...` which stores the refresh token on the originating user encoded in `state`.
- Optional `POST /gmail/callback` remains for programmatic exchanges when a JWT is present.

## Open tracking note

Gmail does not expose native open events. Sends wrap the body in HTML and append a tracking pixel at `/track/open/{prospect_id}` to populate `opened_at` when images load.

## Deploy (Render)

`render.yaml` is included. Set env vars in the Render dashboard and point `APP_BASE_URL` to the public service URL.
