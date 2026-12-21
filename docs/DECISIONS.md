# Decision log

| Date | Decision | Why | Alternatives |
|---|---|---|---|
| 2026-12-21 | Keep the official dataset in `data/`, renamed from `twiggy_genie_v1/`. File contents are unchanged. | A clear, standard folder name for the seed script to read. | Keep the original folder name and point the seed script at it. |
| 2026-12-21 | Treat 26 Dec, 11:59 PM IST as the deadline. | The rules page says 26 Dec and the dashboard says 27 Dec. Late entries are not scored. | Rely on the dashboard date. |

## Still open

- Should restaurants refuse orders outside their opening hours, or only warn? `ENFORCE_OPEN_HOURS` stays `true` until this is decided.
