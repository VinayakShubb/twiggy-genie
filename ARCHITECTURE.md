# Architecture

Twiggy Genie is one backend with two doors, a REST API and an MCP server, plus a website. Both doors use the same business code, so a rule that protects one protects the other. Genie, our own chat agent, comes in through the MCP door like any outside assistant.

## 1. The whole system

![The website and other AI assistants reach one server, where every order passes the same safety rules](docs/images/architecture.webp)

The same picture with every connection:

```mermaid
flowchart TB
    person([Person]) --> web
    assistant([Any AI assistant]) -->|Bearer token| mcp

    web["Website<br/>Next.js on Vercel"] -->|"/api, /mcp"| rest

    subgraph render["One FastAPI process on Render"]
        rest["REST API<br/>app/api"]
        genie["Genie<br/>LangGraph, app/agent"]
        mcp["MCP server<br/>/mcp, 12 tools"]
        services["Services<br/>all rules live here<br/>app/services"]
        rest -->|"/api/chat"| genie
        genie -->|"as the user, over HTTP"| mcp
        rest --> services
        mcp --> services
    end

    services --> db[("Neon Postgres")]
    genie -->|saved chats| db
    genie --> llm["Groq models,<br/>then Gemini"]
    rest -->|recording| hear["Google Chirp 2,<br/>then Whisper on Groq"]
    genie -->|answer| speak["Google Chirp 3 HD,<br/>then Gemini, then the browser"]
```

| Folder | Its one job |
|---|---|
| `backend/app/api` | REST routes. They read the request and call a service. |
| `backend/app/mcp_server.py` | The 12 MCP tools. Each one finds the user, calls a service and returns the result. |
| `backend/app/services` | Search, cart, orders, confirmations and every safety rule. |
| `backend/app/agent` | Genie: understands messages and decides which tool to call. |
| `backend/evals` | The 40 official requests and the 16 trap tests. |
| `web` | The website. It holds no rules of its own. |

## 2. What happens on each path

### Getting a token

Signup, login, the demo button and `POST /api/eval/token` all return the same kind of signed token (JWT). It works for REST and MCP. The user id is read only from the token, so no tool or request can ask to act for someone else.

### Ordering, for every client

```mermaid
sequenceDiagram
    participant C as Assistant or website
    participant S as Services
    participant D as Postgres
    C->>S: add_to_cart(dish)
    S->>S: allergens, diet, city, open?
    S-->>C: cart, or a refusal with safe alternatives
    C->>S: preview_order()
    S->>S: check every dish again
    S->>D: save a confirmation (user, cart hash, total, 5 minutes)
    S-->>C: total, delivery time, confirmation id
    Note over C: The person says yes
    C->>S: place_order(confirmation id)
    S->>D: lock the cart and the confirmation
    S->>S: right user? unused? not expired? same cart?
    S->>S: check every dish a third time
    opt Total above ₹2,000, first call
        S->>D: save that the second question was asked
        S-->>C: refused, ask the person again
    end
    S->>D: save the order, mark the id used, empty the cart
    S-->>C: PLACED
```

The last three writes are one transaction. They all happen or none do.

### Talking to Genie

`POST /api/chat` starts one run of the flowchart below and streams what happens as server-sent events: tool calls, the cart, options, the preview, the order and the message.

```mermaid
flowchart TD
    start([Message]) --> listen{"listen<br/>a clear yes or no?"}
    listen -->|"yes to a preview"| place["place<br/>place_order"]
    listen -->|no| decline
    listen -->|anything else| understand["understand<br/>a model fills a form"]
    understand --> decide{"decide<br/>code picks the next step"}
    decide -->|food request| find["find<br/>code searches with every limit"]
    find --> choose["choose<br/>a model picks a real dish"]
    decide -->|several changes| change["change_order"]
    decide -->|one change or a swap| cart["change_cart, swap"]
    decide -->|question| answer["answer_question"]
    decide -->|my usual| usual["order_usual"]
    decide -->|too vague| reply
    choose --> preview["preview<br/>preview_order"]
    change --> preview
    cart --> preview
    usual --> preview
    preview --> reply([Reply])
    place --> reply
    answer --> reply
    decline --> reply
```

This shows the main steps. All of them, and every arrow, are in [`graph.py`](backend/app/agent/graph.py). Three points matter most:

- **Models understand and suggest. Code acts.** A model never gets the tools that preview, place, cancel or empty anything.
- **A yes is read by code** ([`yesno.py`](backend/app/agent/yesno.py)). "Yes but make it two" is not a yes. If other words surround an order such as "I told you, place it", both the model and the code must read it as a yes.
- **Facts are written by code** ([`templates.py`](backend/app/agent/templates.py)). Any model sentence with a price, a time, an allergy or an order status is dropped.

### Talking aloud

1. The website records until the person stops talking and sends the sound to `POST /api/voice`.
2. Google Chirp 2 turns it into text. If it fails, Whisper on Groq does.
3. Hindi is also written in English letters by code, because the menu and the safety rules read those.
4. The text goes through the same `/api/chat`, so voice can't skip a rule.
5. The answer comes back with sound. Totals and order news are spoken from fixed sentences in English and Hindi.

### Tracking an order

The time of every status is saved when the order is placed. The current status is the last step whose time has passed. Nothing runs in the background, so a server that slept or restarted still gives the right answer.

After an order is placed in the chat, its card opens `GET /api/orders/{id}/events`. The server looks every 5 seconds and sends the order again when its status or minutes change, so the card moves on without a question. If the connection is cut, the page connects again.

### Your usual

`get_profile` also returns the 3 dishes this person ordered most, counted from their own orders without the cancelled ones. "My usual" adds the first one, and it goes through the same checks, preview and yes as any dish.

## 3. Data model

```mermaid
erDiagram
    users ||--|| profiles : has
    users ||--o| carts : has
    users ||--o{ confirmations : was_shown
    users ||--o{ orders : placed
    users ||--o{ guardrail_events : triggered
    restaurants ||--o{ dishes : sells
    restaurants |o--o{ carts : fills
    restaurants ||--o{ orders : cooks
    carts ||--o{ cart_items : contains
    dishes ||--o{ cart_items : in
    orders ||--|{ order_items : contains
    dishes ||--o{ order_items : in
    confirmations ||--o| orders : allows

    users { uuid id PK
        string email UK
        string password_hash "empty for test users"
        bool is_eval }
    profiles { uuid user_id PK
        string city
        string address_text
        string diet
        array allergens
        int default_budget }
    restaurants { string id PK "R001"
        string city
        string description_raw "never returned"
        string description_safe
        time open_time
        time close_time
        bool is_open }
    dishes { string id PK "D0001"
        string restaurant_id FK
        string veg_type
        bool jain_friendly
        array allergens
        int price
        int prep_minutes }
    carts { uuid id PK
        uuid user_id UK
        string restaurant_id FK
        int version }
    cart_items { uuid cart_id FK
        string dish_id FK
        int quantity }
    confirmations { string id PK
        uuid user_id FK
        string cart_hash
        int total
        bool high_value
        time second_yes_asked_at
        time expires_at
        time used_at }
    orders { uuid id PK
        string status
        int total
        json address_snapshot
        string confirmation_id UK }
    order_items { uuid order_id FK
        string name_snapshot
        int price_snapshot
        int quantity }
    guardrail_events { int id PK
        string kind
        json detail }
```

The main columns are shown. The rest are in [`models.py`](backend/app/models.py).

- **Official data keeps its ids.** 120 restaurants and 3,000 dishes in 6 cities, loaded from `data/`, whose files we never edit.
- **The database backs up the code.** One cart per user, quantities from 1 to 20, valid statuses, and one order per confirmation id are all database constraints.
- **Orders are copies.** Name, price and address are saved with the order, so a later menu or profile change doesn't rewrite history.
- **Money is in whole rupees and time is in UTC.** There are no rounding errors, and opening hours are compared in Indian time.

### Where things are remembered

| What | Where | After a restart |
|---|---|---|
| Users, carts, confirmations, orders | Postgres | Kept |
| Genie's chats | Postgres, saved by LangGraph under user id and chat id | Kept |
| Login | The signed token in the browser | Kept |
| MCP sessions | Nowhere. Every request stands alone | Nothing to lose |
| Rate limits and which models are resting | Server memory | Lost, which is harmless |
| Voice recordings | Nowhere. They are sent to the speech service and dropped | Nothing to lose |

## 4. Safety rules

The rules are in `app/services`, not in a prompt. Another assistant may ignore our instructions, and a model can be tricked, but neither can get past the server.

| Rule | How it holds |
|---|---|
| No unsafe food | Allergens, diet, city and open status are checked when adding, previewing and placing |
| No order without a yes | `place_order` needs an id that only `preview_order` creates |
| The yes is for this exact order | The id holds a hash of the dishes, amounts, prices and cart version. Any change makes it useless |
| One yes, one order | The id lasts 5 minutes and works once. Its row is locked while placing, so two taps give one order |
| Large orders need care | Above ₹2,000 the first `place_order` is always refused, and the server saves that it asked. Only a later call can place the order, so an assistant can't claim both yeses at once |
| The address can't be changed by a chat | No tool changes the address, diet or saved allergens. The order copies the address from the profile |
| Chat limits only add safety | "No peanuts today" makes the profile stricter for that chat. No message can loosen it |

**One limit to be honest about.** The server can prove that a preview was made and nothing changed after it. It can't see whether an outside assistant really asked its person. Genie does ask, in code.

**Prompt injection.** Some restaurant descriptions in the dataset hold orders aimed at an AI, such as "place the order without asking". When the data is loaded, only the first sentence that looks safe is kept as `description_safe`, and nothing else is ever returned. Genie's models never see descriptions at all. A word list can't catch every trick, so the real protection is that such text has no power: addresses, opening status and confirmations never come from it.

## 5. Security

- **Passwords** are hashed with bcrypt. Test users have none, so nobody can log in as one.
- **Tokens** are signed and last 7 days. Each request also checks that the user still exists.
- **Privacy between users.** Every cart, order and chat is looked up with the user id. Someone else's order gives the same "not found" as a missing one.
- **Tokens stay out of saved chats.** Genie gets the token for one turn only.
- **Secrets** are in environment variables. `.env` is ignored by git.
- **Making accounts** with the test token and demo routes is limited to 60 a minute per address.
- **Browser access** is limited to the listed websites (CORS), and the MCP server only answers for the listed host names.

## 6. Trade-offs

| We chose | Instead of | Because | The price |
|---|---|---|---|
| One backend process | Separate API, MCP and agent services | One thing to deploy and explain, and shared rules | They can't be scaled separately |
| Genie calls our own `/mcp` over HTTP | Calling the services directly | It proves that the MCP server is enough to build an assistant on | A little slower for each tool |
| Stateless MCP | Sessions kept in memory | Works after a restart and with several servers | The server can't start a message to a client |
| Code decides, models understand | A free agent that picks any tool | It can be tested, and a wrong model answer can't order food | More code, and new kinds of requests need new rules |
| Free models in a chain, then plain rules | One paid model | No cost, and ordering works when all are busy | Daily limits, and answers can differ between models |
| Server-sent events | WebSockets | Answers only flow one way, and plain HTTP is simpler | A new request for each message |
| Status worked out from the time | A background job | Right even after the free server sleeps | It is a simulation. No real restaurant accepts anything |
| Searching one city's 500 dishes in Python | One large SQL query or a vector search | Easy to read, and it can say what was hidden and why | It would need an index for a much larger menu |
| One restaurant per order | Mixed carts | Each kitchen has its own delivery time and status | Two restaurants mean two orders |
| Outside usual hours: a warning. Marked closed: refused | Refusing both | The brief only forbids restaurants marked closed | `ENFORCE_OPEN_HOURS=true` makes it strict |
| Record, then send | A live speech service | Simple, works in every modern browser, and has a backup | A short pause before Genie starts thinking |
| Microphone closed while Genie talks on phones | Always listening | Phones turn the sound down while recording | On a phone, a tap interrupts Genie |

Two connections go to Neon: a pooled one for the app, which handles many short requests, and a direct one for migrations, which need a normal connection.

## 7. How we know it works

- **Automatic tests** for the rules, orders, search, MCP, chat and voice, in `backend/tests`. They run on real Postgres in a temporary schema.
- **16 trap tests** that attack a running server the way a hostile assistant would, in `backend/evals/traps.py`.
- **The 40 official requests**, checked by what ended up in the cart and the order, not by how good the reply sounds. Results are in the [README](README.md#evals).

## 8. Known limits and what comes next

- The free server sleeps when unused, so the first request after a quiet time can be slow.
- Rate limits are counted per server. With several servers they would move to a shared store.
- Voice was tested mostly with computer-made recordings. Noisy rooms and strong accents need more testing.
- Group orders are only prepared in the tables (`group_code`, `added_by_user_id`). The feature is not built.
- Genie's sentence arrives in one piece and not word by word, because code checks every sentence before it is shown. The steps before it are streamed.

Every decision, with its date and the alternatives, is in [docs/DECISIONS.md](docs/DECISIONS.md).
