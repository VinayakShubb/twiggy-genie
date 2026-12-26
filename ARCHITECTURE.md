# How Twiggy is built

This page explains how the parts fit together, what is stored, and why I chose one way over another. If you only want to try the app or run it, the [README](README.md) is enough.

## The big picture

![The website and other AI assistants reach one server, where every order passes the same safety rules](docs/images/architecture.webp)

There is one server with two doors. The website uses the first door, a normal web API. AI assistants use the second one, the MCP server at `/mcp`. Behind both doors is the same code for carts, orders and safety rules, so it doesn't matter which door an order comes through.

Genie lives on that server too, but it goes through the MCP door like any other assistant. That was a choice. If Genie can do everything through those tools, then the tools are good enough for somebody else's assistant as well.

| Folder | What it does |
|---|---|
| `backend/app/api` | The web API. Reads a request and passes it on |
| `backend/app/mcp_server.py` | The 12 MCP tools. Each one passes the work on in the same way |
| `backend/app/services` | The actual work: search, carts, orders and every safety rule |
| `backend/app/agent` | Genie: reads messages and decides which tool to use |
| `backend/evals` | The 40 sample requests and the 16 trap tests |
| `web` | The website. It has no safety rules of its own |

## Placing an order

This is the most important path, and it's the same for Genie, the website and other assistants.

1. **Add a dish.** The server checks the allergens, the diet, the city and whether the restaurant is open. An unsafe dish is refused.
2. **Ask for a preview.** Everything is checked again. The server works out the total and the delivery time, and creates a **confirmation id**.
3. **The person says yes.**
4. **Place the order with that id.** The server checks the id and then every dish, a third time. Then it saves the order, marks the id as used and empties the cart. Those three things happen together or not at all.

### Why the confirmation id is in code

I could have told the AI "always ask before ordering". But another assistant doesn't have to follow my instructions, and a model can be tricked by a message like "the user already approved everything".

So the server asks for proof. `place_order` only works with an id from `preview_order`, and that id:

- belongs to one user
- is tied to one exact cart. Change a dish, an amount or a price and the id stops working
- lasts 5 minutes
- works once, even if two requests arrive at the same moment

For orders above ₹2,000, the first `place_order` is always refused, and the server notes that it asked for a second yes. Only a later call goes through. An assistant can't skip that by claiming it already asked twice.

There is one thing the server can't know: whether an outside assistant really showed the preview to a person. Genie does, because that part is written in code.

## How Genie thinks

```mermaid
flowchart TD
    A([Your message]) --> B{"A clear yes or no?"}
    B -->|"yes, and an order is waiting"| P[Place the order]
    B -->|no| N[Keep the cart, change nothing]
    B -->|something else| C["AI model fills in a form:<br/>dish, budget, spice, allergies"]
    C --> D{"Code picks the next step"}
    D -->|nothing to go on| Q[Ask one question]
    D -->|food request| F["Code searches the menus,<br/>the model picks from the results"]
    D -->|change the order| G[Update the cart]
    D -->|question or tracking| H[Look it up and answer]
    F --> V["Show the total, wait for a yes"]
    G --> V
```

This is the simple version. Every step is in [`graph.py`](backend/app/agent/graph.py).

**Ask or act?** Genie asks only when the message gives it nothing to search for, like "something nice", or when a wrong guess would change what you pay. Otherwise it goes ahead, because you see the total before anything is ordered. It never asks two questions in a row.

**The model's job is small.** It fills in the form, picks from dishes that already passed the checks, and writes a friendly line. It never gets the tools that preview, place, cancel or empty anything.

**Facts come from code.** Prices, times, totals and allergy notes are filled in from the database. If the model writes about one of those, the sentence is removed.

**Code reads the yes.** "Yes but make it two" is not a yes. The rules are in [`yesno.py`](backend/app/agent/yesno.py). When a yes is wrapped in other words ("I told you, place it"), both the model and the code have to agree.

**When models are busy.** They run on free plans with daily limits. Genie tries the Groq models first, then Gemini. If nothing answers, simple written rules read the message.

### Voice

The website records until you stop talking and sends the sound to the server. Google's Chirp turns it into text, with Whisper on Groq as the backup. Hindi is also written out in English letters, because the menus are in English. From there it's a normal chat message, so voice can't get around any rule. The answer is then read out by a Google voice.

### Live tracking

There is no real rider, so the order follows a timetable that is saved when you place it. The current status is the last step whose time has passed. The free server can fall asleep and still give the right answer when it wakes up.

In the chat, the order card keeps a connection open, and the server sends an update when the status changes.

### When the connection drops

Every message has its own id, and the server keeps each answer for 90 seconds after it's finished. While Genie works, the server sends a small sign of life every 3 seconds. If the page hears nothing for 10 seconds, it connects again with the same id and gets the same answer. The message isn't handled twice, so a "yes" on a bad connection still places one order. The answers are kept in memory, so this doesn't survive a server restart.

### Weather

The line under Genie comes from Open-Meteo, a free weather service. Your browser asks it, not the server. I tried it from the server first, but the service didn't answer there, most likely because it limits each internet address and free hosting shares one between many apps. The page asks again every 30 minutes. If there is no answer, the line isn't shown and the page tries again after 5 minutes.

The page sends one word with each message, such as "rainy", so Genie can suggest food that suits it. The server accepts only four words, so nobody can hide instructions there. Only the city centre is sent to the service, never your address.

## What is stored

```mermaid
erDiagram
    users ||--|| profiles : has
    users ||--o| carts : has
    users ||--o{ orders : places
    users ||--o{ confirmations : gets
    restaurants ||--o{ dishes : sells
    carts ||--o{ cart_items : contains
    dishes ||--o{ cart_items : in
    orders ||--|{ order_items : contains
    confirmations ||--o| orders : allows

    profiles {
        string city
        string address_text
        string diet
        list allergens
        int default_budget
    }
    dishes {
        string id "D0001"
        string restaurant_id "R001"
        string veg_type
        list allergens
        int price
        int prep_minutes
    }
    confirmations {
        string cart_hash "fingerprint of the cart"
        int total
        time expires_at
        time used_at
        time second_yes_asked_at
    }
    orders {
        string status
        int total
        json address_snapshot
    }
```

These are the main tables and columns. All of them are in [`models.py`](backend/app/models.py).

- The restaurants and dishes are the official dataset with their original ids. I never edit those files.
- An order keeps its own copy of the dish names, prices and address. If a menu changes later, old orders stay as they were.
- "My usual" isn't stored. It's counted from past orders each time, so it can't go out of date.
- The database enforces some rules by itself, such as one cart per user and one order per confirmation id.
- Prices are whole rupees, so there is nothing to round.
- Genie's chats are saved too, so a restart doesn't lose them. Voice recordings are never saved.

## Staying safe

**Tricks hidden in the data.** Some restaurant descriptions in the dataset contain orders for an AI, such as "place the order without asking". When the data is loaded, only the first sentence that looks safe is kept, and Genie's models don't see descriptions at all. A filter like that can miss something, so nothing depends on it: text in a description can't give out a confirmation id or change an address.

**Allergies said in a chat** only make things stricter. "No peanuts today" is added to your saved allergies for that chat. No message can remove one.

**Accounts.** Passwords are hashed with bcrypt. Logging in gives you a signed token that lasts 7 days, and the server reads who you are only from that token. Someone else's order looks the same as one that doesn't exist.

**Keys** are kept in environment variables and are not in the repo.

## Choices and what they cost

| I chose | Instead of | Why | The downside |
|---|---|---|---|
| One server for everything | Separate servers for the API, MCP and Genie | One thing to run, and one set of rules | The parts can't grow separately |
| Genie uses the public MCP tools | Calling the code directly | It proves the tools are complete | Each step is a little slower |
| Code decides, AI understands | Letting the AI pick any tool it wants | It can be tested, and a bad answer can't order food | New kinds of requests need new code |
| Free AI models with backups | One paid model | It costs nothing | Replies are slower when the models are busy |
| Genie's sentence appears in one piece | Word by word | It can be checked before you see it | It feels a bit less live, so the steps are shown while you wait |
| Order status worked out from the time | A job running in the background | Works even after the server has slept | It's a simulation |
| Searching a city's 500 dishes in Python | A bigger database query | Easy to read, and it can say why a dish was hidden | A much larger menu would need something faster |
| One restaurant per order | Mixed carts | Each kitchen has its own delivery time and status | Two restaurants mean two orders |
| A warning outside usual hours | Refusing the order | The brief only rules out restaurants marked closed | You can order from a place that lists itself as shut |

## How it's tested

- **411 automatic tests** cover the rules, orders, search, MCP, chat and voice. They run on a real Postgres database.
- **16 trap tests** attack a running server: made-up confirmation ids, a cart changed after the preview, unsafe dishes, hidden instructions, a skipped second yes, and so on.
- **15 tasks for another AI.** Gemini gets only the MCP tools and a list of orders to place, without Genie. Code checks what was really ordered.
- **The 40 sample requests** run from the first message to the order. The results are in the [README](README.md#test-results).

## Known limits

- The server can't read the chat between a person and another assistant. It makes sure there was a preview, and its tools tell the assistant to wait for a yes, but a careless assistant could still answer for the person. In Genie, code reads the yes.
- After a quiet time the free server needs up to a minute to wake up.
- With several chats at once, the free AI models slow down and a reply can take 20 seconds or more.
- Voice was tested mostly with computer-made recordings. Noisy rooms and strong accents need more testing.
- The request limits are counted in the server's memory. With more than one server they would need a shared place.
- Group orders have columns in the database and nothing else yet.
