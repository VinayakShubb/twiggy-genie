# AI usage log

| Date | Tool | What AI did | What Shubb checked or changed |
|---|---|---|---|
| 2026-12-21 | AI coding assistant | Checked the dataset against the trap list in my project plan with a script. | Wrote the plan and the trap list, and asked for a summary of the dataset before any code. |
| 2026-12-21 | AI coding assistant | Created the folder structure, `.gitignore`, `.env.example` and starter docs. | Made the repository, the real `.env` and every key by hand. Set the rules: no secrets in code, ids stay unchanged, dataset files are never edited. |
| 2026-12-21 | AI coding assistant | Wrote the database tables, seed script, diet and allergen rules, signup and login, test token endpoint, the first MCP tool, the Render config and their tests. | Created the Render and Neon accounts, set the settings there and opened the live health page. |
| 2026-12-21 | AI coding assistant | Wrote search, the cart, confirmation ids, orders, the status simulator, the other MCP tools, the trap script and their tests. | Decided that opening hours should warn and not refuse, after asking what the brief really says. |
| 2026-12-21 | AI coding assistant | Reviewed the plan for Genie, found a library that would have broken the MCP server, and rewrote the plan. | Asked for the review because the first plan did not look right, and had it explained in simple terms before agreeing. |
| 2026-12-23 | AI coding assistant | Wrote Genie: the graph, instructions, model fallbacks, chat route and tests. Tried it with real models and fixed what they got wrong. | Asked whether everything was tested with the real keys and on the deployed server, and not only with fakes. |
| 2026-12-23 | AI coding assistant | Designed and wrote the web app and drew the food pictures. Clicked through it in a browser at laptop and phone size and fixed what broke. Added the demo login. Rebuilt the look around a live Genie, wrote the ingredient lists and the image prompts in `PROMPTS.md`. | Rejected the first design because it looked like a hackathon project, and approved the second. Then chose the dark District style, the live mascot and a Genie-first home page, and asked for varied food photos. Made the photos, icons and Genie bodies in Gemini, rejected the first restaurant photos as dirty, and asked for the glass look, new fonts, sliders and the chat opening. Made a second set of restaurants, chose the final logo, and asked for more depth on Genie. |
| 2026-12-24 | AI coding assistant | Rewrote how Genie talks: reasons for its picks, choices when a dish is missing, answers to questions, and the checks on the model's words. Tried it in real chats and fixed what sounded wrong. | Found that the replies sounded scripted and negative, and that a missing dish was swapped for an odd one. Asked for a real agent. |
| 2026-12-25 | AI coding assistant | Made Genie handle several order changes at once, added the extra keys as fallbacks, and added voice. Tested voice with computer-made recordings. | Found that only one dish could be added at a time and asked for it to work with any dish. Chose to use several keys and to add voice. |
| 2026-12-25 | AI coding assistant | Built the voice agent: the hands-free screen, the spoken answers in English and Hindi, and the voice fallbacks. Tested it with computer-made recordings in a real browser. | Chose the plan, and picked the voice from samples of all 14 female voices. |
| 2026-12-25 | AI coding assistant | Wrote the eval script, attacked the live server with odd inputs, held about 50 awkward chats with Genie, and fixed what broke. | Asked for edge cases to be tested the way the judges would, and tried the chat and voice by hand on a phone. |
| 2026-12-25 | AI coding assistant | Made the voice agent answer in English, Hindi or Hinglish, and made Hindi allergy words work even when misheard. Tested with 15 computer-made recordings. | Noticed on a phone that spoken Hindi got an English answer. |
| 2026-12-26 | AI coding assistant | Fixed how Genie understands a named dish, a correction and a natural yes. Connected Google's Chirp for hearing, with Groq as the backup, and tested with computer-made recordings. | Found in real chats that Genie went back to an old dish and asked again after a yes. Chose Google for hearing and set up its account. |
| 2026-12-26 | AI coding assistant | Made Genie understand and remember refused dishes. Wrote ARCHITECTURE.md and the new README from the code, with live screenshots and a drawn diagram. | Found in a real chat that refused desserts were still added. Asked for simple words, screenshots and a diagram in the app's theme. |
| 2026-12-26 | AI coding assistant | Designed, wrote and tested the public pages: landing, About, log in and sign up, Contact, Privacy and Terms. | Wrote the brief for every page, approved the plan, asked for the glass look, and asked for the whole path from the landing page to tracking to be tested. |
| 2026-12-26 | AI coding assistant | Designed and wrote the public pages again: the pinned order, the moods, the allergy scene, the cities, the About story and the smaller pages. Checked them with screenshots at two sizes and Lighthouse. | Found that the first version looked generic. Wrote the brief: the order of the sections, how each one moves, the rules for the copy, and what to remove. |
| 2026-12-26 | AI coding assistant | Wrote the phone version of the public pages, with scenes that follow the finger. Checked it at eight phone sizes, and compared every element on laptops with the version before. | Tried the pages on a phone: no scroll animation, lag, and text and photos that were too big. |

| 2026-12-26 | AI coding assistant | Checked the whole project against the brief, point by point: about 100 direct attacks on the API and the MCP server, scripted chats and browser runs on the live link. Fixed what failed and added the tool list, "my usual" and live orders to the chat. | Asked for the project to be judged strictly against the official scoring, and compared the brief's feature list with what was built. |

## Where I checked it

AI wrote most of the code, so checking it was the main work. These problems were found by using the app by hand, not by a test:

- "Suggest a dessert" put a dessert in the cart. Suggesting and adding are now two different things.
- Genie asked again after a clear "yes, place it", first in English and then in spoken Hindi.
- It went back to an old dish after a new one was named, and added desserts that had just been refused.
- A spoken Hindi question got an English answer, and once the words appeared in Urdu letters.
- Ordering after 11 PM without a word about closing time looked wrong. It now shows a warning.

The rules that matter most are checked by programs and not by reading: the automatic tests, the 16 trap tests against the live server, and the 40 official requests.

## Where I did not use AI

**In the product.** These parts are plain code on purpose, because a wrong guess would cost money or be unsafe:

- Allergies, diet, closed restaurants and the ₹2,000 rule
- The confirmation id, and reading the yes
- Prices, totals, delivery times and order status
- Choosing the next step: ask, search, show or order

**In building it.** I decided or did these myself:

- The accounts, keys and settings on GitHub, Render, Neon, Vercel, Groq and Google
- What the product is: one restaurant per order, a warning outside opening hours, and one yes instead of reading the total twice
- The look: rejected the first design and the first restaurant photos, and chose the dark style, the logo and Genie as the home screen
- Genie's voice, picked by listening to samples of all 14 female voices
- Trying the chat and the voice on my own phone, where most of the problems above were found
