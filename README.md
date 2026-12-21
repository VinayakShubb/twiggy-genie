# Twiggy Genie

Order food from any AI assistant, over MCP. Built for India AI Open 2026, Round 2 (AI Engineer, Build level).

Twiggy Genie has three parts: a food-ordering commerce API, a remote MCP server at `/mcp`, and Genie, a web chat agent that orders through the same MCP tools.

## Status

In progress. Working so far:

- Signup, login and profiles
- `POST /api/eval/token`, which creates a test user
- MCP server at `/mcp` with one tool, `get_menu`

Still to come: search, carts, orders, the other MCP tools, Genie, the web app and evals.

## Run the backend

You need Python 3.12 and a Postgres database, for example a free one from Neon.

1. Copy `.env.example` to `backend/.env` and fill in your database links and a long random `JWT_SECRET`.
2. Install, create the tables and load the dataset:

   ```
   cd backend
   python -m venv .venv
   .venv\Scripts\activate          (on Mac or Linux: source .venv/bin/activate)
   pip install -e ".[dev]"
   alembic upgrade head
   python -m app.seed
   ```

3. Start the server:

   ```
   uvicorn app.main:app --reload
   ```

   On Windows, keep `--reload`. The Postgres driver needs the event loop it selects.

API docs are at http://localhost:8000/docs.

## Get a test token

```
curl -X POST http://localhost:8000/api/eval/token -H "Content-Type: application/json" -d '{"diet":"veg","allergens":["peanut"],"city":"Bengaluru","budget":500}'
```

Send it to `/mcp` as `Authorization: Bearer <token>`. The same token works for the REST API.

## Run the tests

```
cd backend
pytest -q
```

The tests create a temporary schema in your database and delete it when they finish.

## More

See [docs/DECISIONS.md](docs/DECISIONS.md) for the decisions made so far and [docs/AI_USAGE.md](docs/AI_USAGE.md) for the AI usage log.
