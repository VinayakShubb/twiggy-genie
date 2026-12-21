# Decision log

| Date | Decision | Why | Alternatives |
|---|---|---|---|
| 2026-12-21 | Keep the official dataset in `data/`, renamed from `twiggy_genie_v1/`. File contents are unchanged. | A clear, standard folder name for the seed script to read. | Keep the original folder name and point the seed script at it. |
| 2026-12-21 | Treat 26 Dec, 11:59 PM IST as the deadline. | The rules page says 26 Dec and the dashboard says 27 Dec. Late entries are not scored. | Rely on the dashboard date. |
| 2026-12-21 | Use the MCP library's own bearer-token check. | It worked in the first trial, so there is less code of ours to explain. | A custom middleware in front of `/mcp`. |
| 2026-12-21 | One token works for both REST and MCP, and each request checks that the user still exists. | One login system. A deleted user is locked out at once. The cost is one small query per request. | Trust the token alone until it expires. |
| 2026-12-21 | Unknown allergens in `/api/eval/token` are refused, but spellings such as "Peanuts" are accepted. | Silently ignoring an allergy would be dangerous. | Ignore unknown names. |
| 2026-12-21 | Tests use a temporary schema in the real Postgres database. | Tests run on the same database type as the live app and never touch real data. | SQLite, which has no array columns, or a local Postgres install. |
| 2026-12-21 | Render builds from the repo root, not `backend/`. | The seed script needs `data/`, which is outside `backend/`. | Keep a second copy of the dataset inside `backend/`. |

## Still open

- Should restaurants refuse orders outside their opening hours, or only warn? `ENFORCE_OPEN_HOURS` stays `true` until this is decided.
