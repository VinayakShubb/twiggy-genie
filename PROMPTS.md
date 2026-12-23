# Image prompts for Gemini

The icons, 40 dishes and five Genie bodies are done and in the app. **8 prompts are left:** the logo, one Genie body, one sheet of dishes and 5 sheets of restaurants.

## How to do it

1. Copy one whole grey box into Gemini. Use the best image model and the largest size it offers.
2. Download the full-size file. A screenshot is too small.
3. Put it in the `IMAGES FOR TWIGGY` folder. Any file name is fine.
4. If one picture is wrong, reply: `Keep everything the same, only redo row 2, picture 3.`

## 1. Twiggy logo

Attach the picture of the orange Genie body to this prompt, so the logo matches it.

```text
An app icon for a food delivery brand called Twiggy. One small character: a round, slightly squashed mango-orange body made of soft matte modelling clay with faint finger marks, rounded and slightly squashed, gentle studio light from the upper left, with a short brown twig and one fresh green leaf on top, like the attached picture. Its face is very simple: two short upright dark oval eyes, each with one tiny white spark, and a small happy smile. The leaf leans to the right and the twig curves slightly, so together they hint at the letter T.

The character sits in the centre and fills 70% of the picture, seen straight from the front. Background: one flat, solid violet, #6A3DF0, edge to edge. Bold, simple shapes that stay clear at 32 pixels. No text, no letters, no border, no rounded frame, no shadow on the background, no extra objects.

Image shape: 1:1 square, highest resolution.
```

## 2. Genie's Late night body

The app uses a recoloured copy of the orange body until this one is made.

```text
One round, wide, sleepy-looking blob, a little flatter than a ball, like a soft pillow. Colour: soft periwinkle blue, #9DBBFF. Material: soft matte modelling clay with faint finger marks, rounded and slightly squashed, gentle studio light from the upper left. A short brown twig with one green leaf on top. No face, no eyes, no mouth, no arms, no legs. Centred, seen straight from the front, filling 60% of the picture. Background: plain pure white, no shadow, no floor line.

Image shape: 1:1 square, highest resolution.
```

## 3. The last six dishes

These six still use drawings in the app.

**`dishes-5.png`** Lemon Rice, Rogan Josh, Crab Masala, Dabeli, Millet Khichdi, Peanut Chikki

```text
One image that is a contact sheet of 6 separate pictures in a strict grid of 3 columns and 2 rows. All cells are exactly the same size, square, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Each cell looks like it was taken on a different day, in a different place, by a different photographer. The camera angle, distance, table surface, background colour and light must change completely from cell to cell exactly as listed, and no two cells may share a table or background. All are real, candid food photos with natural colours, true texture and small imperfections. Keep the main food inside the middle 80% of its cell. No hands, no extra garnish, no glow, no plastic shine, no illustration or 3D render look.

Row 1, left to right:
1. Lemon Rice: loose bright yellow rice with visible whole peanuts, mustard seeds and fried curry leaves, in a shallow brass bowl with a cut lemon beside it. Camera: three-quarter overhead from the right. Place: woven cane mat. Light: bright noon light with leaf shadows.
2. Rogan Josh: bone-in mutton pieces in a thin, deep red oily gravy with whole cardamom and cloves visible, in a wide copper bowl. Camera: low 30 degree view, steam rising softly. Place: carved dark walnut table, blurred Kashmiri papier-mache bowl. Light: cold blue window light with a warm lamp behind.
3. Crab Masala: one cracked crab with claws, coated in a thick, dark brown coconut and pepper masala, in a wide steel dish. Camera: directly overhead, claws reaching to the frame edge. Place: wet dark stone with a fishing net at the corner. Light: cloudy coastal light.
Row 2, left to right:
1. Dabeli: a toasted pav filled with dark, sweet-spicy potato mash, masala peanuts, pomegranate seeds and sev pressed on its sides, on a small steel plate. Camera: extreme close-up of the open side, eye level. Place: bright orange metal stall tray. Light: strong direct sun.
2. Millet Khichdi: soft, porridge-like yellow millet and moong khichdi with peas and a cumin and curry leaf tempering, in a ceramic bowl with a spoon. Camera: 45 degrees, spoon in front out of focus. Place: handwoven beige khadi cloth. Light: gentle rainy-day light.
3. Peanut Chikki: broken rectangular pieces of amber jaggery brittle packed with halved peanuts, stacked unevenly on a small steel plate with crumbs around. Camera: overhead, pieces scattered diagonally. Place: dark teal enamel tray. Light: crisp side light that shows the shine of jaggery.

Image shape: 3:2 landscape, highest resolution.
```

## 4. Restaurants

These replace the first set, which looked old and dirty. Most are now seen from outside. Before you download a sheet, look for stains, wires or peeling paint, and redo any picture you would not want to eat in.

**`restaurants-1.png`**

```text
One image that is a contact sheet of 9 separate pictures in a strict grid of 3 columns and 3 rows. All cells are exactly the same size, 4:3 landscape, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Each cell is a real photo for a premium food delivery app: a place people would love to walk into. Everything is spotless, freshly painted, well kept and carefully designed. Clean walls, clean floors, polished surfaces, healthy plants, inviting light, rich natural colours. Each cell shows a different building with a different colour, time of day and camera position. Outside views show the whole front of the restaurant from across a clean street or path, with a little sky. Shot by a hospitality photographer, sharp, level, realistic materials. Never show: stains, peeling paint, damp, cracks, rust, bare tube lights, hanging wires, rubbish, clutter, buckets, plastic chairs or crowds. No readable signs or logos, no illustration or 3D render look.

Row 1, left to right:
1. South Indian restaurant. Outside: a smart modern darshini on a leafy Bengaluru street, cream stone front, brass-framed glass doors, warm light inside, early morning.
2. South Indian restaurant. Outside: a restored white bungalow with a red tiled roof, polished wooden pillars and a neat garden path, soft morning sun.
3. South Indian restaurant. Inside: a bright cafe with spotless white walls, light oak tables, brass lamps and big green plants by a tall clean window.
Row 2, left to right:
1. South Indian restaurant. Outside: a Chettinad-style house with carved teak doors, a polished black stone porch and a fresh flower rangoli, golden hour.
2. South Indian restaurant. Outside: a small corner tiffin cafe with a mint green front, a clean striped awning and two bistro tables, bright noon.
3. North Indian restaurant. Outside: a stylish highway dhaba, clean new brick, a wide timber porch, rows of warm festoon lights, deep blue dusk.
Row 3, left to right:
1. North Indian restaurant. Outside: an elegant city restaurant with dark green panelled walls, large arched windows and trimmed hedges, evening.
2. North Indian restaurant. Outside: a white Lutyens-style building with columns, brass lanterns and cane chairs on a veranda, late afternoon.
3. North Indian restaurant. Outside: a pale pink haveli courtyard restaurant, scalloped arches, white tablecloths, a small fountain, sunset.

Image shape: 4:3 landscape, highest resolution.
```

**`restaurants-2.png`**

```text
One image that is a contact sheet of 9 separate pictures in a strict grid of 3 columns and 3 rows. All cells are exactly the same size, 4:3 landscape, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Each cell is a real photo for a premium food delivery app: a place people would love to walk into. Everything is spotless, freshly painted, well kept and carefully designed. Clean walls, clean floors, polished surfaces, healthy plants, inviting light, rich natural colours. Each cell shows a different building with a different colour, time of day and camera position. Outside views show the whole front of the restaurant from across a clean street or path, with a little sky. Shot by a hospitality photographer, sharp, level, realistic materials. Never show: stains, peeling paint, damp, cracks, rust, bare tube lights, hanging wires, rubbish, clutter, buckets, plastic chairs or crowds. No readable signs or logos, no illustration or 3D render look.

Row 1, left to right:
1. North Indian restaurant. Inside: a modern Punjabi grill with a gleaming copper tandoor behind clean glass, walnut tables and soft amber light.
2. Biryani restaurant. Outside: a deep teal restaurant front with polished copper pots displayed in a spotless window, warm evening light.
3. Biryani restaurant. Outside: a grand Hyderabadi restaurant with cream arches, tall lit windows and marble steps, blue hour.
Row 2, left to right:
1. Biryani restaurant. Inside: a fine Awadhi dining room with carved white screens, midnight blue velvet chairs and brass lamps.
2. Biryani restaurant. Outside: a neat takeaway shop with a mustard yellow tiled front, a clean steel counter and a wooden bench, daylight.
3. Biryani restaurant. Outside: a family restaurant with a sage green front, planters full of flowers and glass double doors, late afternoon.
Row 3, left to right:
1. Chinese restaurant. Outside: a glossy red lacquered front with round moon-shaped windows and paper lanterns, wet reflections on the street, night.
2. Chinese restaurant. Inside: a spotless open kitchen with white tiles, polished steel and a tall wok flame, seen from a clean marble counter.
3. Chinese restaurant. Outside: a slim black timber noodle bar with a lit window full of stools and a pale cloth curtain, dusk.

Image shape: 4:3 landscape, highest resolution.
```

**`restaurants-3.png`**

```text
One image that is a contact sheet of 9 separate pictures in a strict grid of 3 columns and 3 rows. All cells are exactly the same size, 4:3 landscape, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Each cell is a real photo for a premium food delivery app: a place people would love to walk into. Everything is spotless, freshly painted, well kept and carefully designed. Clean walls, clean floors, polished surfaces, healthy plants, inviting light, rich natural colours. Each cell shows a different building with a different colour, time of day and camera position. Outside views show the whole front of the restaurant from across a clean street or path, with a little sky. Shot by a hospitality photographer, sharp, level, realistic materials. Never show: stains, peeling paint, damp, cracks, rust, bare tube lights, hanging wires, rubbish, clutter, buckets, plastic chairs or crowds. No readable signs or logos, no illustration or 3D render look.

Row 1, left to right:
1. Chinese restaurant. Outside: a shiny new red food truck with folding tables and bulbs strung above it in a clean city plaza, night.
2. Chinese restaurant. Outside: a jade green tiled restaurant with bamboo in tall pots and a round doorway, soft daylight.
3. Street Food restaurant. Outside: a bright turquoise chaat kiosk with clean glass jars and a scalloped white awning, sunny afternoon.
Row 2, left to right:
1. Street Food restaurant. Outside: a modern pav bhaji shop with an orange tiled counter, a shining flat griddle and warm bulbs, evening.
2. Street Food restaurant. Inside: a colourful cafe with a clean terrazzo floor, painted chairs in yellow and blue and a large mural of shapes.
3. Street Food restaurant. Outside: a kathi roll shop with a cobalt blue front, a wide serving window and tidy high stools, late afternoon.
Row 3, left to right:
1. Street Food restaurant. Outside: a clean open-air food court with timber stalls, striped canopies and festoon lights, twilight.
2. Seafood restaurant. Outside: a white beach house restaurant with blue shutters and cane chairs on a timber deck, palm trees and calm sea behind, morning.
3. Seafood restaurant. Outside: a navy and white seafood restaurant with big windows and rope railings on a clean harbour walk, noon.

Image shape: 4:3 landscape, highest resolution.
```

**`restaurants-4.png`**

```text
One image that is a contact sheet of 9 separate pictures in a strict grid of 3 columns and 3 rows. All cells are exactly the same size, 4:3 landscape, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Each cell is a real photo for a premium food delivery app: a place people would love to walk into. Everything is spotless, freshly painted, well kept and carefully designed. Clean walls, clean floors, polished surfaces, healthy plants, inviting light, rich natural colours. Each cell shows a different building with a different colour, time of day and camera position. Outside views show the whole front of the restaurant from across a clean street or path, with a little sky. Shot by a hospitality photographer, sharp, level, realistic materials. Never show: stains, peeling paint, damp, cracks, rust, bare tube lights, hanging wires, rubbish, clutter, buckets, plastic chairs or crowds. No readable signs or logos, no illustration or 3D render look.

Row 1, left to right:
1. Seafood restaurant. Outside: a Goan villa painted warm yellow with white trim, a tiled porch and bougainvillea, afternoon.
2. Seafood restaurant. Inside: a modern grill with pale wood, a clean open fire behind glass and woven lamps, evening.
3. Seafood restaurant. Outside: a glass-walled restaurant on a pier with every table lit, pink and orange sunset over the water.
Row 2, left to right:
1. Healthy restaurant. Outside: a white cafe with a large round window, pale oak door and olive trees in pots, crisp morning light.
2. Healthy restaurant. Outside: a glasshouse cafe full of green plants with white iron frames, soft daylight.
3. Healthy restaurant. Inside: a calm millet kitchen with sand coloured walls, neat jars on oak shelves and a clean stone counter.
Row 3, left to right:
1. Healthy restaurant. Outside: a small lunch bar with a pale yellow front, a hatch window and a clean timber bench, bright noon.
2. Healthy restaurant. Outside: a rooftop garden cafe with white umbrellas, wooden tables and a city view, blue sky.
3. Desserts restaurant. Outside: a luxury mithai shop with an emerald green front, gold trim and lit glass displays of sweets, evening.

Image shape: 4:3 landscape, highest resolution.
```

**`restaurants-5.png`**

```text
One image that is a contact sheet of 4 separate pictures in a strict grid of 2 columns and 2 rows. All cells are exactly the same size, 4:3 landscape, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Each cell is a real photo for a premium food delivery app: a place people would love to walk into. Everything is spotless, freshly painted, well kept and carefully designed. Clean walls, clean floors, polished surfaces, healthy plants, inviting light, rich natural colours. Each cell shows a different building with a different colour, time of day and camera position. Outside views show the whole front of the restaurant from across a clean street or path, with a little sky. Shot by a hospitality photographer, sharp, level, realistic materials. Never show: stains, peeling paint, damp, cracks, rust, bare tube lights, hanging wires, rubbish, clutter, buckets, plastic chairs or crowds. No readable signs or logos, no illustration or 3D render look.

Row 1, left to right:
1. Desserts restaurant. Outside: a soft pink dessert bar with a curved glass window and a marble step, daylight.
2. Desserts restaurant. Inside: a polished modern sweet shop with brass-edged glass cases, white marble and pendant lamps.
Row 2, left to right:
1. Desserts restaurant. Outside: a cosy bakery with a powder blue wooden front, cakes in a clean window and flower boxes, morning.
2. Desserts restaurant. Outside: a retro ice cream and falooda parlour with a mint and cherry red front, chrome stools and a checkered step, sunset.

Image shape: 4:3 landscape, highest resolution.
```
