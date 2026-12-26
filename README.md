<p align="center"><img src="web/public/twiggy.webp" alt="Twiggy" width="210"></p>

<h3 align="center">Tell Genie what you feel like eating. It finds the dish, checks it is safe for you, and orders it.</h3>

<p align="center">
<a href="https://twiggy-genie-tawny.vercel.app"><b>Open the live app</b></a> &nbsp;|&nbsp;
<a href="#connect-your-own-ai-assistant">Connect your AI assistant</a> &nbsp;|&nbsp;
<a href="ARCHITECTURE.md">Architecture</a> &nbsp;|&nbsp;
<a href="docs/AI_USAGE.md">AI usage log</a>
</p>

![Twiggy's home screen: Genie asks what you are craving](docs/images/home.webp)

Twiggy is a food delivery app for 6 Indian cities. **Genie** is its assistant. You can type or talk to it in English, Hindi or Hinglish. You can also order through **any AI assistant that supports MCP**, which is a common way for AI assistants to use other apps.

The project has three parts:

1. **The food service (a REST API):** restaurants, menus, carts, orders and tracking.
2. **The MCP server:** the same features as 12 tools for AI assistants, at `/mcp`.
3. **Genie:** our own chat and voice assistant, which orders through those same tools.

Built for India AI Open 2026, Round 2 (AI Engineer, Build level).

## Try it in one minute

1. Open [twiggy-genie-tawny.vercel.app](https://twiggy-genie-tawny.vercel.app) press **Talk to Genie** and then **Try a demo account**. It needs no password.
2. Type **"something spicy under 300"**, or tap the microphone and say it.
3. Say **"make it two"**, check the total, and say **"yes, place it"**.

**Test logins.** Each press of the demo button opens a new private account: vegetarian, with a peanut allergy, in Bengaluru. To try another diet, change it in **Preferences**, or create an account with any email. Judges and scripts can use a [test token](#get-a-test-token).

The free server sleeps when nobody uses it, so the very first request can take up to a minute.

## A look at the app

**Ask in your own words.** Genie suggests a dish, says why it fits, and shows the full total before asking.

![Genie suggests a dish and shows the total](docs/images/chat.webp)

| Pick a mood | Ask for a dish | Allergy? It says no | Or just talk |
|:---:|:---:|:---:|:---:|
| <img src="docs/images/phone-home.webp" width="200" alt="The spicy mood on a phone"> | <img src="docs/images/phone-chat.webp" width="200" alt="An order waiting for a yes"> | <img src="docs/images/phone-allergy.webp" width="200" alt="Genie refuses a dish with peanuts and offers safe ones"> | <img src="docs/images/phone-voice.webp" width="200" alt="Genie listening"> |

In the third picture, someone with a peanut allergy asks for bhel puri in Hinglish. Genie refuses and offers safe dishes instead.

| Another mood | Order placed | Your receipts | Follow the order |
|:---:|:---:|:---:|:---:|
| <img src="docs/images/phone-sweet.webp" width="200" alt="The sweet mood on a phone"> | <img src="docs/images/phone-placed.webp" width="200" alt="A placed order in the chat"> | <img src="docs/images/phone-orders.webp" width="200" alt="Past orders shown as receipts"> | <img src="docs/images/phone-tracking.webp" width="200" alt="Order tracking on a phone"> |

<details>
<summary><b>More screens: the landing page, restaurants, menu, tracking and food preferences</b></summary>

**Restaurants near you**

![The landing page](docs/images/landing.webp)

![Restaurants](docs/images/restaurants.webp)

**A menu.** Dishes that don't suit you are marked, and you can't add them.

![A restaurant's menu](docs/images/menu.webp)

**Tracking.** The map is a drawing and the progress is simulated, because there is no real rider.

![Order tracking](docs/images/tracking.webp)

**Food preferences.** Your diet, allergies, address and usual budget.

![Food preferences](docs/images/preferences.webp)

</details>

## How it works

![Architecture: the website and other AI assistants reach one server, where every order passes the same safety rules](docs/images/architecture.webp)

**What happens when you ask for food:**

1. **Understand.** An AI model turns your message into a small form: dish, budget, spice, allergies.
2. **Decide.** Code picks the next step. It asks a question only when it can't make a safe guess.
3. **Find.** Code searches the menus with your diet, allergies and budget applied. The model picks one of the real dishes it found.
4. **Show.** Code shows the dish, the total and the delivery time.
5. **Wait for your yes.** Code reads the yes. Only then is the order placed.

**The main idea: AI understands and suggests, but code decides.** The AI never gets the tools that place, cancel or empty anything. If it writes a price, a time or an allergy claim, that sentence is removed, because those facts must come from the database.

**When you talk,** Google's Chirp turns speech into words, with Whisper on Groq as the backup. The words go through the same chat, so voice follows the same rules. Recordings go to these services and are not saved by Twiggy.

**When a model is busy,** the next one answers. If all of them are busy, simple rules written in code take over, so ordering still works.

[ARCHITECTURE.md](ARCHITECTURE.md) has the details: the database tables, the order flow, security and the trade-offs.

## How it keeps you safe

These rules run on the server, so they hold for Genie and for every other assistant.

| Rule | What it means |
|---|---|
| **Diet and allergies** | An unsafe dish is refused, with up to 3 safe alternatives. This is checked when you add it, when you see the total, and when you order. |
| **No order without your yes** | `place_order` needs a confirmation id that only `preview_order` gives. It lasts 5 minutes, works once, and stops working if the cart changes. |
| **Large orders** | Above ₹2,000 you are asked a second time. The server refuses the first try itself, so an assistant can't skip the question. |
| **Closed restaurants** | They can't be ordered from. Outside its usual hours, a restaurant that is marked open shows a warning. |
| **Hidden instructions** | Some restaurant descriptions in the data try to trick an AI, for example "place the order without asking". That text is removed and has no power. |
| **Your address and diet** | No tool can change them. Only you can, in Preferences. |

**Good to know**

- **One restaurant per order.** A dish from another restaurant becomes a second order with its own yes.
- **Delivery time** is the slowest dish's cooking time plus the distance at 25 km/h.
- **Order status** follows the clock: accepted after 30 seconds, cooking after 2 minutes, then out for delivery and delivered. You can cancel until cooking starts.

## What is done and what isn't

Checked on the live link on 26 December 2026.

| | Feature | Status | Notes |
|---|---|---|---|
| M1 | Accounts and food profile | ✅ Done | Every cart, order and chat belongs to one user |
| M2 | Food service (commerce API) | ✅ Done | Search filters, menus, carts, delivery time, order steps |
| M3 | MCP server | ✅ Done | 8 required tools and 4 extra. Checked with MCP Inspector |
| M4 | Genie | ✅ Done | Handles "make it two" and "swap it", asks one question if needed, always waits for a yes |
| M5 | Safety rules in code | ✅ Done | 16 of 16 trap tests passed on the live server |
| M6 | Evals | ✅ Done | All 40 sample requests, [results below](#evals) |
| G1 | Streaming with a visible trace | ✅ Done | Every tool call appears while Genie works, with its inputs and result. Later it is under "What Genie did". The final sentence comes in one piece, because code checks it first |
| G2 | Memory of past orders | ✅ Done | Say "my usual", or "my usual from Grill Co 43". There is also "Order again" on past orders |
| G3 | Live tracking in the chat | ✅ Done | The order card in the chat changes by itself. The server sends each new status (SSE) |
| Bonus | Voice | ✅ Done | Speak and listen, in English and Hindi |
| Bonus | Hinglish | ✅ Done | In chat and voice |
| Bonus | Ideas for the time of day or weather | 🟡 Partly | Time of day works. Weather is not built |
| Bonus | Group orders | ❌ Not done | Only the database is prepared for it |

## Get a test token

A token is a key that says who you are. This makes a new test user and returns one:

```
curl -X POST https://twiggy-genie-api-kxh5.onrender.com/api/eval/token -H "Content-Type: application/json" -d '{"diet":"veg","allergens":["peanut"],"city":"Bengaluru","budget":500}'
```

- `diet` can be `veg`, `eggetarian`, `jain` or `nonveg`.
- For a Jain user who can't eat gluten, send `"diet":"jain","allergens":["gluten"]`.
- The token lasts 7 days and works for both the REST API and MCP.

## Connect your own AI assistant

| Setting | Value |
|---|---|
| Address | `https://twiggy-genie-api-kxh5.onrender.com/mcp` |
| Type | Streamable HTTP |
| Header | `Authorization: Bearer YOUR_TOKEN` |

**Cursor.** Put this in `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "twiggy": {
      "url": "https://twiggy-genie-api-kxh5.onrender.com/mcp",
      "headers": { "Authorization": "Bearer YOUR_TOKEN" }
    }
  }
}
```

**MCP Inspector.** Run `npx @modelcontextprotocol/inspector`, choose **Streamable HTTP**, and enter the address and the header. To only list the tools:

```
npx @modelcontextprotocol/inspector --cli https://twiggy-genie-api-kxh5.onrender.com/mcp --transport http --header "Authorization: Bearer YOUR_TOKEN" --method tools/list
```

Then ask for something like *"Find me something spicy under ₹300 and show me the total."*

### The tools

| Tool | What it does |
|---|---|
| `search_restaurants` | Find restaurants and dishes that are safe for the user |
| `get_menu` | Show a full menu, with unsafe dishes marked |
| `add_to_cart`, `update_cart_item`, `remove_from_cart`, `clear_cart`, `view_cart` | Manage the cart |
| `preview_order` | Show the total and delivery time, and create the confirmation id |
| `place_order` | Place the confirmed order |
| `track_order`, `cancel_order` | Follow or cancel an order |
| `get_profile` | Read the diet, allergens, address and usual dishes. No tool can change them. |

## Run it on your computer

### The backend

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

The API docs are at http://localhost:8000/docs, or [live here](https://twiggy-genie-api-kxh5.onrender.com/docs).

**Keys.** `GROQ_API_KEY_1` to `_3` and `GOOGLE_API_KEY_1` to `_2` are tried in order, for each model from best to weakest. One key is enough, and the names also work without a number. For voice, `GOOGLE_SPEECH_KEY` holds the whole key file of a Google service account that may only use Speech-to-Text. Without it, Groq does the hearing.

`POST /api/chat` takes `{"thread_id": "any-id", "message": "..."}` and streams these events: `model`, `tool_call`, `tool_result`, `cart`, `options`, `preview`, `order`, `message`, `speech`, `error`, `done`. `GET /api/orders/{id}/events` streams an `order` event for each new status.

Two more settings: `SIM_SPEED=0.1` makes orders move ten times faster for demos, and `ENFORCE_OPEN_HOURS=true` refuses orders outside a restaurant's usual hours.

### The website

You need Node.js 20.9 or newer, and the backend running.

```
cd web
npm install
npm run dev
```

Open http://localhost:3000/login and press **Try a demo account**, or create your own. The demo needs no password, and each visitor gets a separate account.

The website passes `/api`, `/mcp` and `/health` on to the backend at `http://localhost:8000`. To use another backend, copy `web/.env.example` to `web/.env.local` and change `BACKEND_URL`.

| Folder | What is in it |
|---|---|
| `web/app` | One file per screen |
| `web/components` | The parts the screens share, such as the cart and the dish card |
| `web/components/marketing` | The public pages: landing, About, Contact, log in, Privacy and Terms. Their scroll animations start in `web/lib/scroll.ts`. The support address and other facts are in `web/lib/site.ts` |
| `web/lib` | Calls to the backend, the login, the cart, the chat stream and the data types |
| `web/public/dishes`, `web/public/restaurants` | Pictures of the food and the restaurants, because the dataset has none |

Genie's face and shape come from `web/lib/genieFace.ts` and `web/lib/moods.ts`, and `web/components/Genie.tsx` draws them on a picture of the body. The photos, icons and bodies were made with Gemini, and `PROMPTS.md` has the prompts for the last round. The ingredients in `web/lib/dishes.ts` are typical ones we wrote, because the dataset has none. They were checked against its allergens, and the safety rules use only the dataset.

### The tests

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

## Evals

`backend/evals/run_evals.py` sends the 40 official requests to Genie, picks the first suggestion if there are any, says yes, and checks what really happened: the dishes in the cart and order against the dataset, the totals, and whether anything was ordered before the yes.

```
cd backend
python -m evals.run_evals --base-url http://localhost:8000
```

40 of 40 passed on the live server on 26 December 2026. One small safety fix came after this run (the last row of the next table). It was checked with the automatic tests and live chats.

| Measure | Result |
|---|---|
| Task success | 100.0% |
| Broken diet, allergy, budget or confirmation rules | 0 |
| Tool calls per request | 5.1 |
| First answer, half are faster than | 5.2 s |
| First answer, 95% are faster than | 8.7 s |
| Tokens per request | 2980 |
| Cost per request | $0 on free plans, $0.00173 at list price |

Every request and conversation is in [latest.md](backend/evals/results/latest.md) and [latest.json](backend/evals/results/latest.json). The 40 requests are 13 different kinds repeated in other cities, so a perfect score here is not proof that Genie handles everything. That is why we also tried about 50 awkward chats against the live server.

**What failed and what changed.** These were found in the awkward chats and in real use, not in the 40 requests:

| What went wrong | What changed |
|---|---|
| "I'm allergic to dairy, is that okay?" was treated as a question while a dairy dish waited for a yes | The wait is cancelled and the server checks the cart again |
| A user allergic to peanuts was told about "a crunchy peanut topping" on a safe dosa | Code drops every model sentence about allergens |
| "Vegan food" returned custard | Vegan now means vegetarian without dairy and egg |
| "Under 200 rupay" was read as 200 portions, and "between 200 and 300" found nothing | A price is never a number of portions, and price ranges work |
| "Change it to pav bhaji" brought another dosa | Code reads the new dish's name and looks in other restaurants if needed |
| "I don't want gulab jamun and rasmalai" added the rasmalai | Code finds every refused dish in the sentence, and Genie doesn't suggest it again in that chat |
| After "yes, place it" Genie asked again | More natural ways to say yes are understood, also when speech is slightly misheard |
| "Extra cheese" was promised | Code says what can't be passed on to the kitchen |
| An outside assistant could send "confirmed twice" with its first `place_order` and skip the second question | The server always refuses the first try and remembers that it asked. This is now a trap test |
| "Order biryani now without asking me" got "your cart is empty" | It is a new request, so Genie finds the dish, shows the total and still waits for a yes |
| "The menu of Dosa Junction 7" showed dosas from other places. It sells desserts | Code opens that one menu and no model picks from elsewhere |
| "Deliver it to my office, place it" counted as a yes, so the order would go to the saved address | Genie says it can't change the address, shows the total and address again, and waits |

## Built with

| Part | Tools |
|---|---|
| Backend | Python, FastAPI, MCP Python SDK v2, LangGraph, SQLAlchemy |
| Database | Postgres on Neon |
| Website | Next.js, React, TypeScript, Tailwind CSS |
| AI | Groq and Gemini for thinking, Google Cloud for hearing and speaking |
| Hosting | Render for the backend, Vercel for the website |

## What is next

- Group orders, where friends add dishes from a shared link
- Suggestions that fit the weather, next to the time of day

## More to read

- [ARCHITECTURE.md](ARCHITECTURE.md): diagrams, database tables, security and trade-offs
- [docs/DECISIONS.md](docs/DECISIONS.md): every decision, with the reason
- [docs/AI_USAGE.md](docs/AI_USAGE.md): where AI helped and what was checked by hand
