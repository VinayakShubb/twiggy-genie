<p align="center"><img src="web/public/twiggy.webp" alt="Twiggy" width="200"></p>

<h3 align="center">Tell Genie what you feel like eating. It finds the dish, checks it's safe for you, and orders it.</h3>

<p align="center">
<a href="https://twiggy-genie-tawny.vercel.app"><b>Open the live app</b></a> &nbsp;|&nbsp;
<a href="#use-it-from-your-own-ai-assistant">Connect your AI assistant</a> &nbsp;|&nbsp;
<a href="ARCHITECTURE.md">How it's built</a>
</p>

![Genie asking what you are craving](docs/images/home.webp)

## What Twiggy is

Most food apps make you scroll through hundreds of dishes. In Twiggy you just say what you want. Genie, its assistant, finds a dish, shows you the total, and places the order once you say yes. You can type or talk, in English, Hindi or Hinglish.

There are 120 restaurants and 3,000 dishes across Bengaluru, Mumbai, Delhi, Hyderabad, Chennai and Pune. They come from the dataset for India AI Open 2026, which I built this for (Round 2, AI Engineer, Build level). The orders are simulated, so nobody cooks anything and nobody pays.

### Try it

1. Open [the app](https://twiggy-genie-tawny.vercel.app), press **Log in**, then **Try a demo account**. There's no password.
2. Type "something spicy under 300", or tap the mic and say it.
3. Say "make it two", look at the total, and say "yes".

Every press of the demo button makes a new account for you: vegetarian, allergic to peanuts, living in Bengaluru. You can change the diet and allergies in **Preferences**, or sign up with any email.

The server is on a free plan and sleeps when nobody is around. If it was asleep, the first reply can take up to a minute.

### What a chat looks like

A real one, shortened:

> **You:** something spicy under ₹300 that arrives in 30 minutes<br>
> **Genie:** A crispy Mysore Masala Dosa will hit the spot. 1 from Sweet Corner 85, ₹272, about 17 minutes. Shall I place it?<br>
> **You:** make it two<br>
> **Genie:** Done. The total is now ₹544, which is over your usual budget of ₹500. Shall I place it?<br>
> **You:** yes<br>
> **Genie:** Order placed!

After that, the order card in the chat updates by itself: accepted, preparing, out for delivery, delivered. Next time you can say "my usual" and Genie brings back the dish you order most.

If you only say "something nice", Genie asks one question first. If you give it anything to work with, like a dish, a price or "spicy", it goes ahead and finds something.

| It shows what it did | It says no when it should | You can follow the order |
|:---:|:---:|:---:|
| <img src="docs/images/phone-chat.webp" width="230" alt="An order waiting for a yes, with the list of steps Genie took"> | <img src="docs/images/phone-allergy.webp" width="230" alt="Genie refuses bhel puri because of a peanut allergy and offers three safe dishes"> | <img src="docs/images/phone-tracking.webp" width="230" alt="The tracking screen"> |

### What Genie won't do

- **Order something unsafe for you.** Ask for bhel puri with a peanut allergy and it refuses, even if you insist. It offers up to three safe dishes when it can find them.
- **Order without a yes.** You always see the total first. Above ₹2,000 it asks twice.
- **Change your address or diet.** Only you can, in Preferences. So nobody can talk Genie into sending your food somewhere else.
- **Order from a closed restaurant.** If a place is marked open but it's past its usual hours, you get a warning and can still order.
- **Mix two restaurants in one order.** They cook and deliver separately, so the second one becomes its own order.

## How it works

There are three parts:

1. **The food service.** A normal web API with the restaurants, menus, carts and orders.
2. **The MCP server.** MCP is a standard way for AI assistants to use other apps. Ours gives them 12 actions, called tools, such as "search" or "add to cart".
3. **Genie.** The chat and voice assistant on the website. It orders through the same 12 tools as any other assistant and has no shortcut of its own.

When you send a message, this happens:

1. An AI model reads it and fills in a small form: dish, budget, spice level, allergies.
2. Normal code looks at the form and decides what to do next.
3. Code searches the menus and drops everything that doesn't suit you. The model picks from what is left.
4. Code adds up the total and the delivery time, and shows them to you.
5. The order waits until you say yes. Code reads the yes too.

So **the AI understands and suggests, and the code decides.** The model can't place an order, and it can't make up a price: if its text mentions a price, a delivery time or an allergy, that sentence is thrown away and the real value from the database is used.

Voice works the same way. Google turns your speech into text, the text goes through the same chat, and the answer is read back to you. Recordings are not saved by Twiggy.

The AI models run on free plans, so they do hit their limits. When one is busy the next one answers, and if all of them are busy, simple written rules take over so you can still order.

[ARCHITECTURE.md](ARCHITECTURE.md) goes through all of this step by step.

| Part | Built with |
|---|---|
| Server | Python, FastAPI, the MCP Python SDK, LangGraph |
| Database | Postgres on Neon |
| Website | Next.js, React, TypeScript, Tailwind CSS |
| AI | Groq and Gemini for understanding, Google Cloud for speech |
| Hosting | Render for the server, Vercel for the website |

## What's done

Checked on the live link on 26 December 2026.

| | Feature | Status | Notes |
|---|---|---|---|
| M1 | Accounts and food profile | ✅ Done | Each cart, order and chat belongs to one user |
| M2 | Food service (API) | ✅ Done | Search filters, menus, carts, delivery time, order steps |
| M3 | MCP server | ✅ Done | The 8 required tools and 4 extra ones. Tested with MCP Inspector |
| M4 | Genie | ✅ Done | Understands "make it two" and "swap it", and always waits for a yes |
| M5 | Safety rules in code | ✅ Done | 16 of 16 trap tests pass on the live server |
| M6 | Evals | ✅ Done | All 40 sample requests, [results below](#test-results) |
| G1 | Streaming with a tool trace | ✅ Done | Each step shows up live and stays under "What Genie did". Genie's final sentence arrives in one piece, because it's checked first |
| G2 | Memory of past orders | ✅ Done | "My usual", and "Order again" on old orders |
| G3 | Live tracking in the chat | ✅ Done | The order card updates by itself |
| Bonus | Voice | ✅ Done | Talk and listen, in English and Hindi |
| Bonus | Hinglish | ✅ Done | In chat and in voice |
| Bonus | Ideas for the time of day | ✅ Done | Genie knows if it's lunch, dinner or late night when it picks a dish |

## Use it from your own AI assistant

First get a test token. It's a key that tells the server who you are. This creates a new test user and returns the token:

```
curl -X POST https://twiggy-genie-api-kxh5.onrender.com/api/eval/token -H "Content-Type: application/json" -d '{"diet":"veg","allergens":["peanut"],"city":"Bengaluru","budget":500}'
```

`diet` can be `veg`, `eggetarian`, `jain` or `nonveg`. The token works for 7 days, on both the API and the MCP server.

Then connect with these settings:

| Setting | Value |
|---|---|
| Address | `https://twiggy-genie-api-kxh5.onrender.com/mcp` |
| Type | Streamable HTTP |
| Header | `Authorization: Bearer YOUR_TOKEN` |

For Cursor, put this in `.cursor/mcp.json`:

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

For a quick look without an assistant, list the tools with MCP Inspector:

```
npx @modelcontextprotocol/inspector --cli https://twiggy-genie-api-kxh5.onrender.com/mcp --transport http --header "Authorization: Bearer YOUR_TOKEN" --method tools/list
```

| Tool | What it does |
|---|---|
| `search_restaurants` | Finds restaurants and dishes that are safe for the user |
| `get_menu` | Shows a full menu and marks the unsafe dishes |
| `add_to_cart`, `update_cart_item`, `remove_from_cart`, `clear_cart`, `view_cart` | Manage the cart |
| `preview_order` | Shows the total and gives out the confirmation id |
| `place_order` | Places the order. It needs that confirmation id |
| `track_order`, `cancel_order` | Follow or cancel an order |
| `get_profile` | Reads the diet, allergies, address and usual dishes |

The normal API is documented [here](https://twiggy-genie-api-kxh5.onrender.com/docs).

## Run it on your computer

**The server.** You need Python 3.12 and a Postgres database. A free one from Neon is fine.

1. Copy `.env.example` to `backend/.env`. Fill in your database links and a long random `JWT_SECRET`.
2. Install everything, create the tables and load the dataset:

   ```
   cd backend
   python -m venv .venv
   .venv\Scripts\activate          (on Mac or Linux: source .venv/bin/activate)
   pip install -e ".[dev]"
   alembic upgrade head
   python -m app.seed
   ```

3. Start it with `uvicorn app.main:app --reload`. Keep `--reload` on Windows, because the Postgres driver needs it there.

One Groq key (`GROQ_API_KEY_1`) is enough for Genie. The other keys in `.env.example` are backups, or are for voice.

**The website.** You need Node.js 20.9 or newer.

```
cd web
npm install
npm run dev
```

Open http://localhost:3000/login. The website looks for the server at `http://localhost:8000`. To use another one, copy `web/.env.example` to `web/.env.local` and change `BACKEND_URL`.

**The tests.** Run these inside `backend`:

| Command | What it checks |
|---|---|
| `pytest -q` | 407 automatic tests. They use a temporary space in your database and clean up after themselves |
| `python -m evals.traps --base-url http://localhost:8000` | 16 traps, sent to a running server the way a badly behaved assistant would |
| `python -m evals.mock_judge --base-url http://localhost:8000` | Another AI (Gemini) orders through MCP without Genie: 15 tasks, some of them traps. Add `--reckless` for one that is told to order at any cost |
| `python -m evals.run_evals --base-url http://localhost:8000` | The 40 sample requests, from the first message to the order |

Two settings are handy for a demo: `SIM_SPEED=0.1` makes orders move ten times faster, and `ENFORCE_OPEN_HOURS=true` refuses orders outside a restaurant's usual hours.

## Test results

The eval script sends the 40 official requests to Genie, answers like a user would, and then checks the cart and the order against the dataset. It doesn't judge how nice the reply sounds.

All 40 passed on the live server on 26 December 2026:

| Measure | Result |
|---|---|
| Task success | 100.0% |
| Broken diet, allergy, budget or confirmation rules | 0 |
| Tool calls per request | 5.1 |
| Time to first answer | Half within 5.2 s, 95% within 8.7 s |
| Tokens per request | 2980 |
| Cost per request | $0 on free plans, $0.00173 at list price |

Don't read too much into the 100%. The 40 requests are really 13 different ones repeated in other cities. After this run I also changed one safety rule (the last one in the table below) and checked that change with the automatic tests and live chats. Every request is listed in [latest.md](backend/evals/results/latest.md).

Most real problems showed up when using the app and trying awkward messages. Some of them:

| What went wrong | What changed |
|---|---|
| "I'm allergic to dairy, is that okay?" was treated as a question while a dairy dish was waiting for a yes | The wait is cancelled and the cart is checked again |
| "Under 200 rupay" was read as 200 portions | A price can't become a number of portions |
| "I don't want gulab jamun and rasmalai" added the rasmalai | Refused dishes are found in code and not suggested again in that chat |
| Genie asked again after a clear "yes, place it" | Many more ways of saying yes are understood, also when speech is slightly misheard |
| Another assistant could claim both yeses at once on a large order | The server always refuses the first try and remembers that it asked |
| Without Genie, another AI took "order one idli sambar" as the yes and ordered before showing the total, in 4 of 12 tries | The tools now tell it to stop after the preview and wait. In the next 12 tries it always waited |
| "Deliver it to my office, place it" counted as a yes, though the food would go to the saved address | Genie says it can't change the address and asks again |

## How I used AI

The plan and the architecture idea were mine: one server with two doors, and safety rules in code where a prompt can't bend them. An AI coding assistant wrote most of the code.

- **Website.** AI built the frontend. I turned down the first design, then chose the dark look, the logo and Genie as the home screen.
- **Genie and the server.** AI wrote this code from my plan. I had the first plan for Genie reworked because it didn't look right, and I kept testing the chat and sending back what failed. Several rows in the table above came from that.
- **Voice.** The first version used Whisper on Groq, which AI suggested. I moved it to Google's Chirp, which got Hindi and food names right more often on the same recordings, and kept Groq as the backup. A spoken order goes through the same checks and needs the same yes as a typed one.
- **How it was checked.** The automatic tests, the trap tests and the 40 sample requests, plus my own chats and voice orders on a phone.
- **Where the app doesn't use AI.** Allergies, prices, totals, delivery times, reading the yes and placing the order are all plain code.

## What's next

- Group orders, where friends add dishes from a shared link
- Suggestions that fit the weather
- Faster replies when the free AI models are busy

The food photos, icons and Genie's looks were made with Gemini.
