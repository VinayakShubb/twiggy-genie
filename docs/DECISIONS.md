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
| 2026-12-21 | Outside its opening hours a restaurant only gets a warning. `is_open: false` always blocks the order. `ENFORCE_OPEN_HOURS=true` turns on strict refusals. | The brief only forbids ordering from restaurants marked closed. Every restaurant is outside its hours from 2 to 10 AM, so strict refusals would fail any test run at that time. | Refuse outside hours as well. |
| 2026-12-21 | Delivery time = slowest dish + straight-line distance at 25 km/h, rounded up. | The dataset has no delivery times. 25 km/h is a normal scooter speed in a city. | A paid maps API, or a fixed 30 minutes. |
| 2026-12-21 | The confirmation id is a row in the database, tied to a hash of the cart and the cart's version number. It lasts 5 minutes and works once. | The rule holds for every AI client. Even changing the cart and changing it back makes the id useless. | A rule in the prompt, which a client can ignore. |
| 2026-12-21 | `place_order` locks the cart row and the confirmation row until the order is saved. | Two taps at the same moment give one order, not two. | Check first and hope nothing changes. |
| 2026-12-21 | Every guardrail runs three times: on add, on preview and on place. | The profile or the restaurant can change after a dish was added. | Check only when adding. |
| 2026-12-21 | Order status is worked out from saved times, not by a background job. | The free server can sleep or restart and the status is still right. | A background worker that updates orders. |
| 2026-12-21 | Search loads one city's 500 dishes and filters them in Python. | It is simple to read, and it can count what was hidden and why. | One large SQL query, or a search engine. |
| 2026-12-21 | Search words are matched with the dish name and the real cuisine. A restaurant is matched only by its name in full, or by two or more words of it. | Restaurant names mislead: Dosa Junction 7 sells desserts. | Match any word anywhere. |
| 2026-12-21 | The high-value rule is an extra yes for orders over ₹2,000. | It is the limit in my plan. A group order this large should not go through by accident. | One yes for every order. |
| 2026-12-21 | Cart routes use the dish id, not a separate cart item id. | A dish appears once per user in a cart, so a second id adds nothing. | Cart item ids. |
| 2026-12-21 | Genie talks to `/mcp` with our own small client on the `mcp` package. | A dry run showed that `langchain-mcp-adapters` 0.3.2 needs `mcp` below version 2. Installing it would replace our version and break the server. | Move the server back to MCP version 1, or let Genie skip MCP. |
| 2026-12-21 | The model can search and change the cart, but code alone previews, places, cancels and empties. | A misunderstood message or a trick in a menu can't place or cancel anything. | Give the model every tool and rely on instructions. |
| 2026-12-21 | Only a message that is entirely a yes counts as a yes, and the model never decides it. | "Yes but make it two" must not place the old order. | Look for the word yes, or ask the model. |
| 2026-12-21 | Code runs the first search, and the model gets at most 3 calls per turn with shortened results. | A full search result is about 1,150 tokens and the free limit is about 8,000 a minute. | A free tool loop of up to 6 steps. |
| 2026-12-21 | Allergies mentioned in a chat are kept in the state and sent by code with every search, add and preview. | The model could forget to pass them on. | Mention them in the instructions only. |
| 2026-12-21 | Saved chats are keyed by user id and thread id together. | A thread id alone would let one user open another user's chat. | A separate table of thread owners. |
| 2026-12-23 | Genie proposes a real order by default and only lists dishes for "show me". | Most of the official sample requests never say "order" but expect a preview. Nothing is placed without a yes. | List options first, which adds a step every time. |
| 2026-12-23 | When every model is busy, simple rules fill the form. | The free limits are small, and people must still be able to order. | Show an error and ask them to come back. |
| 2026-12-23 | Code checks what the model understood: budget, time, diet and allergies. | In real runs one model missed a budget and another invented a diet. | Trust the model, or write longer instructions. |
| 2026-12-23 | A diet counts for the whole chat only after "I am vegetarian" or similar. | "Veg biryani" describes one dish, not the person. | Remember every diet word. |
| 2026-12-23 | Picking "the second one" from a list uses no model. | It is faster, free and never misread. A model got this wrong in testing. | Let the model work it out. |
| 2026-12-23 | If no restaurant sells the dish, Genie proposes the closest one and says so. If the dish is unsafe, it only lists safe ones. | No restaurant in Pune sells biryani. For an allergy, the user should choose. | Say no and stop. |
| 2026-12-23 | The user's token is passed to LangGraph as context, not as state. | State is saved in the database. A login token must not be. | Keep it in the state. |
| 2026-12-23 | A turn runs in its own task and finishes even if the page is closed. | An order can't be left half done. | Tie the turn to the open page. |
| 2026-12-23 | An overloaded model is skipped after 10 seconds and rested for a minute, and choosing a dish uses at most 2 model calls. | The last backup model timed out in testing, and one request used 4 calls of a limit of 100 a day. | Wait longer, or allow more searches. |
| 2026-12-23 | The website passes `/api` and `/mcp` on to the backend, so the browser talks to one site only. | No cross-site rules to set up, and the API and MCP server also work on the website's link. | Call the backend's own address from the browser. |
| 2026-12-23 | The chat stream is sent with `no-transform`. | The website compressed it, so all progress arrived at once at the end. | Turn compression off for the whole website. |
| 2026-12-23 | The buttons on Genie's order card send "yes" and "no" as chat messages. | There is one path for placing an order in the chat, with the same checks as a typed yes. | A separate order request from the card. |
| 2026-12-23 | The cart screen also shows a preview first, and orders over ₹2,000 need a second press. | The rule must hold with and without Genie. | Place the order straight from the cart. |
| 2026-12-23 | A new user must choose a diet before seeing any food, and nothing is chosen for them. | We can't tell what is safe without it, and a wrong guess could suggest food they don't eat. | Start everyone as veg. |
| 2026-12-23 | The app has no page for test results. They go in the README. | Customers don't need them, and the app should feel like a real product. | A public `/evals` page. |
| 2026-12-23 | The tracking screen asks for the status every 5 seconds until the order is finished. | It is simple and survives a restart of the free server. | Push updates from the server, which can be added later. |
| 2026-12-23 | Dishes have drawings, shared by similar dishes. | The dataset has no photos, and we may use drawings we made freely. | Stock photos. |
| 2026-12-23 | The demo button opens a new account for each visitor, already set to vegetarian with a peanut allergy. | Two judges on one shared login would change each other's cart, orders and chat. The allergy shows the safety rules straight away. | One shared demo email and password. |
| 2026-12-23 | REST search returns up to 20 restaurants. The MCP tool still stops at 10. | A city has 20 restaurants and the home screen shows them all. Short MCP answers save model tokens. | Pages of 10. |
