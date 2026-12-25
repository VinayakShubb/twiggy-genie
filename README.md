# Twiggy Genie

Order food from any AI assistant, over MCP. Built for India AI Open 2026, Round 2 (AI Engineer, Build level).

Twiggy Genie has three parts: a food-ordering commerce API, a remote MCP server at `/mcp`, and Genie, a web chat agent that orders through the same MCP tools.

**Try it:** [twiggy-genie-tawny.vercel.app](https://twiggy-genie-tawny.vercel.app). Press **Try the demo account** on the login page.

## Status

In progress. Working so far:

- Signup, login and profiles
- `POST /api/eval/token`, which creates a test user
- Search, cart, order preview, ordering, tracking and cancelling, over REST and MCP
- MCP server at `/mcp` with 12 tools
- Genie, the chat agent, at `POST /api/chat`
- The web app: a home screen where Genie takes the order, plus login, food preferences, restaurants, menus, cart, order tracking and past orders
- Voice: tap the microphone once and talk with Genie in English, Hindi or Hinglish. It answers aloud, shows the cards, and listens again

Still to come: evals.

## How Genie works

Genie is a LangGraph flowchart that orders through our own `/mcp`, like any outside assistant.

1. **Understand.** A model turns the message into a small form (dish, budget, spice, allergies). English, Hindi and Hinglish work.
2. **Decide.** Code asks at most one question, and only when there is no safe default. Otherwise it acts.
3. **Choose.** Code searches with every limit applied. The model picks a dish, or searches again at most once, and says why it fits. If nobody in the city sells the dish, Genie says so and offers two or three others, and the user chooses.
4. **Preview.** Code shows the total and delivery time.
5. **Yes.** Only a message that is entirely a yes places the order. No model is involved in that step.

The model never gets the tools that preview, place, cancel or empty anything, and code drops any of its sentences that mention a price, a time, an allergy or an order status. If a model is busy, the next one answers. If all of them are, simple rules take over and ordering still works.

**Voice.** One tap starts a conversation: Genie listens, answers aloud, and listens again. `POST /api/voice` turns each recording into words with Whisper on Groq. The words go through the same `/api/chat`, so voice follows every rule above. Totals and order news are spoken from sentences written in code, in English and Hindi. A yes counts only if the whole answer was heard, or if the button with the total was tapped. The voice is Google Cloud Text-to-Speech, then Gemini, then the browser. Recordings go to Groq and spoken answers to Google. Twiggy doesn't save either.

**Keys.** `GROQ_API_KEY_1` to `_3` and `GOOGLE_API_KEY_1` to `_2` are tried in order, for each model from best to weakest. One key is enough, and the names also work without a number.

`POST /api/chat` takes `{"thread_id": "any-id", "message": "..."}` and streams these events: `model`, `tool_call`, `tool_result`, `cart`, `options`, `preview`, `order`, `message`, `error`, `done`.

## How it behaves

- **Safety.** Dishes that break the user's diet or allergies are refused with up to 3 safe alternatives. This is checked when adding, previewing and placing.
- **Confirmation.** `place_order` needs the id from `preview_order`. The id lasts 5 minutes, works once, and stops working if the cart changes. Orders over ₹2,000 need a second yes.
- **One restaurant per order.** A dish from another restaurant is offered as a second order, which starts when the first one is placed and needs its own yes. "Suggest" only shows ideas and never changes the cart.
- **Delivery time.** The slowest dish's cooking time plus the straight-line distance at 25 km/h, rounded up.
- **Opening hours.** A restaurant marked closed can't be ordered from. Outside its usual hours, the order is allowed with a warning. Set `ENFORCE_OPEN_HOURS=true` to refuse those orders too.
- **Order status.** Simulated from the time: accepted after 30 seconds, preparing after 2 minutes, out for delivery when the food is ready, delivered at the promised time. An order can be cancelled until the kitchen starts. `SIM_SPEED=0.1` makes this ten times faster.

## MCP tools

| Tool | What it does |
|---|---|
| `search_restaurants` | Find restaurants and dishes that are safe for the user |
| `get_menu` | Show a full menu, with unsafe dishes marked |
| `add_to_cart`, `update_cart_item`, `remove_from_cart`, `clear_cart`, `view_cart` | Manage the cart |
| `preview_order` | Show the total and delivery time, and create the confirmation id |
| `place_order` | Place the confirmed order |
| `track_order`, `cancel_order` | Follow or cancel an order |
| `get_profile` | Read the diet, allergens and address. No tool can change them. |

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

## Run the web app

You need Node.js 20.9 or newer, and the backend running.

```
cd web
npm install
npm run dev
```

Open http://localhost:3000 and press **Try the demo account**, or create your own. The demo needs no password, and each visitor gets a separate account.

The website passes `/api`, `/mcp` and `/health` on to the backend at `http://localhost:8000`. To use another backend, copy `web/.env.example` to `web/.env.local` and change `BACKEND_URL`.

| Folder | What is in it |
|---|---|
| `web/app` | One file per screen |
| `web/components` | The parts the screens share, such as the cart and the dish card |
| `web/lib` | Calls to the backend, the login, the cart, the chat stream and the data types |
| `web/public/food` | Drawings of the dishes, because the dataset has no photos |

Genie's face and shape come from `web/lib/genieFace.ts` and `web/lib/moods.ts`, and `web/components/Genie.tsx` draws them on a picture of the body. The photos, icons and bodies were made with Gemini, and `PROMPTS.md` has the prompts for the last round. The ingredients in `web/lib/dishes.ts` are typical ones we wrote, because the dataset has none. They were checked against its allergens, and the safety rules use only the dataset.

The map on the tracking screen is a drawing. Order status is simulated, so there is no real rider to locate.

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

To test a running server the way an outside AI assistant would use it:

```
python -m evals.traps --base-url http://localhost:8000
```

This creates test users and orders on that server.

## More

See [docs/DECISIONS.md](docs/DECISIONS.md) for the decisions made so far and [docs/AI_USAGE.md](docs/AI_USAGE.md) for the AI usage log.
