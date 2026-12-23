# Image prompts for Gemini

**12 prompts make everything:** 1 for the icons, 8 for the dishes and 3 for the restaurants. Each one makes a sheet of many pictures, and the sheets get cut into single pictures afterwards.

## How to do it

1. Copy one whole grey box into Gemini. Use the best image model and the largest size it offers, because each picture is only a part of the sheet.
2. Save the sheet under the name above its box, in `design/images/sheets`. Download the full-size file. A screenshot is too small.
3. Compare it with the list in the box. The order matters, because the pictures are cut and named by their place.
4. If one picture is wrong, reply: `Keep everything the same, only redo row 2, picture 3.`

**Check the food, not only the look.** If a sheet shows cashews, cream or peanuts on a dish whose text doesn't mention them, redo that picture. A person with an allergy would trust the photo.

One photo per dish is enough: the menu has 3,000 items, but only 46 different dishes. The 40 restaurant photos cover all 120 restaurants, and no two in the same city share one.

The Genie mascot images go in `design/images/genie`.

## 1. Icons

**`icons.png`**

```text
One image that is a contact sheet of 8 separate pictures in a strict grid of 4 columns and 2 rows. All cells are exactly the same size, square, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Every cell holds one app icon object in the same soft matte clay 3D style, with rounded edges and simple shapes, natural food colours and violet #6A3DF0 as the accent, soft studio light from the top left, three-quarter front view, centred with free space around it, easy to read when small. Flat pure white background in every cell, no floor shadow.

Row 1, left to right:
1. a round steel masala dabba used as a food basket, its lid leaning on it, a samosa and a green chilli peeking out
2. a three-tier steel tiffin carrier with a violet clasp and handle
3. a small violet chef's hat with a wooden spoon tucked in its band
4. a copper handi with its lid slightly open and one soft curl of steam
Row 2, left to right:
1. a round steel serving dish with a dome lid slightly lifted, warm light inside
2. a map pin whose round head is a lemon slice
3. a small violet delivery scooter with a steel tiffin strapped on the back
4. a chubby five-point star made of yellow mango candy

Image shape: 2:1 landscape, highest resolution.
```

## 2. Dishes

**`dishes-1.png`** Masala Dosa, Butter Chicken, Veg Hakka Noodles, Pani Puri, Quinoa Salad, Gulab Jamun

```text
One image that is a contact sheet of 6 separate pictures in a strict grid of 3 columns and 2 rows. All cells are exactly the same size, square, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Each cell looks like it was taken on a different day, in a different place, by a different photographer. The camera angle, distance, table surface, background colour and light must change completely from cell to cell exactly as listed, and no two cells may share a table or background. All are real, candid food photos with natural colours, true texture and small imperfections. Keep the main food inside the middle 80% of its cell. No hands, no extra garnish, no glow, no plastic shine, no illustration or 3D render look.

Row 1, left to right:
1. Masala Dosa: one long golden dosa, crisp and unevenly browned, folded over a yellow potato filling that spills slightly from one end, on a banana leaf over a steel plate with small steel bowls of sambar, coconut chutney and tomato chutney. Camera: low side view along the length of the dosa. Place: steel counter of a busy darshini, blurred griddle and steam behind. Light: bright cool morning light.
2. Butter Chicken: charred tandoori chicken pieces half sunk in a smooth orange tomato gravy with a loose swirl of cream and a little melted butter, in a hammered copper bowl. Camera: tight close-up from 30 degrees, bowl partly cut off by the frame. Place: deep maroon tablecloth, blurred brass lamp behind. Light: warm low evening light.
3. Veg Hakka Noodles: a tangled heap of thin stir-fried noodles with cabbage, carrot and capsicum strips, slightly smoky and glossy, on a white plate with chopsticks and chilli vinegar. Camera: straight-on eye level, noodles lifted by chopsticks resting on the plate. Place: black lacquer table, blurred red paper lanterns. Light: moody red and amber restaurant light.
Row 2, left to right:
1. Pani Puri: six thin, uneven, crisp puris on a steel plate, two cracked open and filled with potato and chickpeas, a glass bowl of green mint water next to them. Camera: directly overhead, flat lay. Place: turquoise painted street cart top with worn paint. Light: hard midday sun with sharp shadows.
2. Quinoa Salad: fluffy quinoa with small cucumber and tomato cubes, sliced almonds, pomegranate and torn mint, in a ceramic bowl. Camera: 45 degrees from the right corner. Place: white marble cafe table beside a green plant. Light: airy, bright window light.
3. Gulab Jamun: four dark brown gulab jamuns of slightly different size in thin sugar syrup, one cut in half to show the soft inside, in a small glass bowl. Camera: very close macro of the cut piece, shallow focus. Place: dark blue ceramic tile, blurred marigold flowers. Light: soft golden backlight shining through the syrup.

Image shape: 3:2 landscape, highest resolution.
```

**`dishes-2.png`** Mysore Masala Dosa, Hyderabadi Chicken Biryani, Fish Fry, Vada Pav, Dal Makhani, Fruit Custard

```text
One image that is a contact sheet of 6 separate pictures in a strict grid of 3 columns and 2 rows. All cells are exactly the same size, square, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Each cell looks like it was taken on a different day, in a different place, by a different photographer. The camera angle, distance, table surface, background colour and light must change completely from cell to cell exactly as listed, and no two cells may share a table or background. All are real, candid food photos with natural colours, true texture and small imperfections. Keep the main food inside the middle 80% of its cell. No hands, no extra garnish, no glow, no plastic shine, no illustration or 3D render look.

Row 1, left to right:
1. Mysore Masala Dosa: a dosa cut into three pieces and opened a little to show the brick-red chutney smeared inside and the potato filling, on a round steel plate with coconut chutney. Camera: directly overhead, plate off-centre to the left. Place: dark green banana leaf covering the whole table. Light: soft overcast daylight.
2. Hyderabadi Chicken Biryani: layered biryani with white, yellow and saffron-orange rice grains, two bone-in chicken pieces showing through, dark fried onions and mint, scooped from a copper handi onto a plate. Camera: low angle looking up at the heaped rice. Place: old marble table of a Hyderabadi cafe, mirrors blurred behind. Light: warm yellow tube-lit evening.
3. Fish Fry: two thick slices of bone-in fish with a dark red, crisp masala crust, on a banana leaf with onion rings, fried curry leaves and a lemon wedge. Camera: 45 degrees, close, slightly tilted camera. Place: weathered pale blue wooden plank by the sea, sand blurred behind. Light: strong afternoon sun.
Row 2, left to right:
1. Vada Pav: a soft pav split around a golden fried potato vada, dry red garlic chutney falling out, a fried green chilli beside it, on a sheet of plain paper. Camera: eye level, front on. Place: plain brown paper on a stall counter, blurred Mumbai street at night. Light: neon and bulb light, bluish shadows.
2. Dal Makhani: dark, thick, slow-cooked black lentils with a few whole kidney beans, a thin trail of cream and butter melting at the edge, in a small brass handi. Camera: overhead, only two thirds of the handi in the frame. Place: rough black slate. Light: single side light, deep shadows.
3. Fruit Custard: pale yellow pouring custard with pieces of apple, banana and grapes and some pomegranate seeds, in a glass dessert bowl. Camera: eye level side view showing the layers of fruit through the glass. Place: pastel pink tabletop and plain pink wall. Light: bright, even daylight.

Image shape: 3:2 landscape, highest resolution.
```

**`dishes-3.png`** Idli Sambar, Paneer Butter Masala, Kung Pao Chicken, Bhel Puri, Grilled Chicken Bowl, Chocolate Brownie

```text
One image that is a contact sheet of 6 separate pictures in a strict grid of 3 columns and 2 rows. All cells are exactly the same size, square, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Each cell looks like it was taken on a different day, in a different place, by a different photographer. The camera angle, distance, table surface, background colour and light must change completely from cell to cell exactly as listed, and no two cells may share a table or background. All are real, candid food photos with natural colours, true texture and small imperfections. Keep the main food inside the middle 80% of its cell. No hands, no extra garnish, no glow, no plastic shine, no illustration or 3D render look.

Row 1, left to right:
1. Idli Sambar: three soft white idlis with tiny surface pores, one half dipped in a wide steel bowl of hot sambar with drumstick pieces, coconut chutney on the side. Camera: three-quarter view from low left. Place: red oxide floor-tile table in a village home, blurred brass pot. Light: early sunlight in stripes through a window grille.
2. Paneer Butter Masala: uneven paneer cubes in a thick, glossy orange tomato gravy with crushed kasuri methi and a small pat of melting butter, in a hammered copper bowl. Camera: overhead close-up filling the frame with gravy and paneer. Place: white cotton cloth with a thin blue border. Light: clean, soft daylight.
3. Kung Pao Chicken: small diced chicken with whole roasted peanuts, dry red chillies and spring onion in a sticky dark glaze, in a shallow white bowl. Camera: 30 degrees from the front, shallow focus on the peanuts. Place: dark grey concrete counter, wok flame blurred behind. Light: orange fire light from behind.
Row 2, left to right:
1. Bhel Puri: puffed rice mixed with onion, tomato, peanuts and brown tamarind chutney, topped with fine yellow sev and coriander, in a cone of plain paper. Camera: eye level, paper cone held upright in a metal stand. Place: Chowpatty beach blurred behind at sunset. Light: pink and orange sunset light.
2. Grilled Chicken Bowl: sliced grilled chicken breast with dark grill marks over brown rice, with broccoli, carrot and sweet corn, in a deep ceramic bowl. Camera: directly overhead, bowl centred. Place: sage green linen cloth. Light: fresh morning light.
3. Chocolate Brownie: one thick square brownie with a thin crackled top and a fudgy inside showing on the cut side, crumbs around it, on a small white plate. Camera: low side view of the cut face. Place: dark walnut board, blurred coffee machine. Light: moody light from the right.

Image shape: 3:2 landscape, highest resolution.
```

**`dishes-4.png`** Medu Vada, Mutton Biryani, Schezwan Fried Rice, Pav Bhaji, Paneer Tikka Salad, Rasmalai

```text
One image that is a contact sheet of 6 separate pictures in a strict grid of 3 columns and 2 rows. All cells are exactly the same size, square, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Each cell looks like it was taken on a different day, in a different place, by a different photographer. The camera angle, distance, table surface, background colour and light must change completely from cell to cell exactly as listed, and no two cells may share a table or background. All are real, candid food photos with natural colours, true texture and small imperfections. Keep the main food inside the middle 80% of its cell. No hands, no extra garnish, no glow, no plastic shine, no illustration or 3D render look.

Row 1, left to right:
1. Medu Vada: three deep-brown ring-shaped vadas with rough crackly crusts, one broken open to show the fluffy white inside, with coconut chutney and sambar in steel bowls. Camera: tight 45 degree close-up on the broken vada. Place: yellow painted wooden bench outside a tiffin shop. Light: bright side sun.
2. Mutton Biryani: long-grain biryani with tender bone-in mutton pieces, browned masala stuck to some grains, fried onions on top, in a wide clay handi with its lid leaning next to it. Camera: directly overhead into the open handi. Place: earthy terracotta tiles. Light: soft shade light.
3. Schezwan Fried Rice: reddish-orange fried rice with small diced vegetables and spring onion, loose grains with wok-browned bits, in a white bowl. Camera: low front view, bowl large in the frame. Place: glossy red tabletop, blurred kitchen hatch. Light: cool fluorescent light mixed with warm bulbs.
Row 2, left to right:
1. Pav Bhaji: coarse mashed red-orange bhaji with butter melting on top, two butter-toasted pav, chopped onion and a lemon wedge on a steel plate. Camera: 30 degrees from behind the pav. Place: edge of a huge black iron tawa, blurred butter and steam. Light: evening stall bulbs overhead.
2. Paneer Tikka Salad: charred orange paneer tikka cubes over torn lettuce, cucumber, capsicum and onion rings, in a wide ceramic bowl. Camera: overhead at an angle, bowl cut off at the right. Place: light oak table with a crumpled grey napkin. Light: soft white light from above.
3. Rasmalai: three flat, soft chenna discs in thin pale yellow saffron milk with slivered pistachios, in a shallow ceramic bowl. Camera: eye level across the surface of the milk. Place: silver tray on deep emerald velvet. Light: candle-warm light.

Image shape: 3:2 landscape, highest resolution.
```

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

**`dishes-6.png`** Rava Upma, Aloo Paratha, Egg Biryani, Veg Manchurian, Chicken Kathi Roll, Sprouts Chaat

```text
One image that is a contact sheet of 6 separate pictures in a strict grid of 3 columns and 2 rows. All cells are exactly the same size, square, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Each cell looks like it was taken on a different day, in a different place, by a different photographer. The camera angle, distance, table surface, background colour and light must change completely from cell to cell exactly as listed, and no two cells may share a table or background. All are real, candid food photos with natural colours, true texture and small imperfections. Keep the main food inside the middle 80% of its cell. No hands, no extra garnish, no glow, no plastic shine, no illustration or 3D render look.

Row 1, left to right:
1. Rava Upma: a soft, moist mound of semolina upma with golden cashews and curry leaves on a small steel plate, a spoon resting in it and a lemon wedge. Camera: eye level, close. Place: blue and white checked tablecloth, blurred filter coffee. Light: soft kitchen morning light.
2. Aloo Paratha: two hand-rolled parathas with uneven brown spots, one torn to show the potato filling, butter melting on top, with a bowl of curd and mango pickle on a steel plate. Camera: low side view of the stacked, torn parathas. Place: charpai rope and wood at a highway dhaba, green field blurred behind. Light: golden early sun.
3. Egg Biryani: biryani rice with three halved boiled eggs whose outsides are lightly fried with masala, fried onions and mint, on a plain white restaurant plate. Camera: 30 degrees from the left, plate slightly cut off. Place: plain white laminate canteen table, steel jug blurred. Light: flat, honest indoor light.
Row 2, left to right:
1. Veg Manchurian: rough, irregular fried vegetable balls in a dark brown glossy garlic sauce with spring onion, in a shallow black bowl. Camera: overhead close-up. Place: black and white patterned floor-tile surface. Light: hard flash-like light from the top.
2. Chicken Kathi Roll: a flaky egg-coated paratha rolled around charred chicken pieces and sliced onion, half wrapped in plain white paper, the open end facing the camera. Camera: eye level, roll leaning towards the camera. Place: red brick ledge, blurred Kolkata street. Light: late afternoon sun.
3. Sprouts Chaat: moong sprouts tossed with small cubes of cucumber and tomato, pomegranate and coriander, in a ceramic bowl with a squeezed lemon half. Camera: 45 degrees, bowl in the lower left corner of the frame. Place: garden table with real grass blurred behind. Light: dappled sun through trees.

Image shape: 3:2 landscape, highest resolution.
```

**`dishes-7.png`** Chettinad Chicken, Chole Bhature, Paneer Biryani, Chilli Paneer, Prawn Curry, Jeera Rice

```text
One image that is a contact sheet of 6 separate pictures in a strict grid of 3 columns and 2 rows. All cells are exactly the same size, square, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Each cell looks like it was taken on a different day, in a different place, by a different photographer. The camera angle, distance, table surface, background colour and light must change completely from cell to cell exactly as listed, and no two cells may share a table or background. All are real, candid food photos with natural colours, true texture and small imperfections. Keep the main food inside the middle 80% of its cell. No hands, no extra garnish, no glow, no plastic shine, no illustration or 3D render look.

Row 1, left to right:
1. Chettinad Chicken: bone-in chicken pieces in a dark brown, oily, coarse pepper and coconut masala with fried curry leaves and whole red chillies, in a small black iron kadai. Camera: low, tight side view over the rim of the kadai. Place: black granite kitchen slab, scattered blur of whole spices behind. Light: dark scene with one warm side light.
2. Chole Bhature: one large puffed golden bhatura that has begun to sink, beside a bowl of dark brown chole with sliced onion, green chilli and pickle on a steel plate. Camera: eye level, bhatura towering in the frame. Place: worn green table of an old Delhi eatery. Light: bright doorway light from behind.
3. Paneer Biryani: layered biryani with browned paneer cubes, golden cashews, fried onions and mint in a shallow brass handi. Camera: three-quarter overhead from the back. Place: mustard yellow silk runner on dark wood. Light: warm festive light.
Row 2, left to right:
1. Chilli Paneer: batter-fried paneer cubes with capsicum and onion petals and slit green chillies in a light coat of dark sauce, on a white oval plate. Camera: 30 degrees, very close, shallow focus. Place: bamboo mat, blurred blue wall. Light: soft evening lamp light.
2. Prawn Curry: curled pink prawns with tails on, in an orange coconut gravy with curry leaves and small oil spots, in a clay bowl. Camera: overhead, bowl near the top of the frame. Place: whitewashed wooden table with a torn coconut half. Light: bright, breezy beach shack light.
3. Jeera Rice: long separate grains of white basmati rice with toasted cumin seeds, one bay leaf and a little chopped coriander, in an oval steel serving dish. Camera: low side view, grains sharp at the front. Place: folded charcoal grey napkin on pale stone. Light: soft light from the left.

Image shape: 3:2 landscape, highest resolution.
```

**`dishes-8.png`** Kadai Paneer, Veg Dum Biryani, Egg Fried Rice, Veg Thali (Coastal)

```text
One image that is a contact sheet of 4 separate pictures in a strict grid of 2 columns and 2 rows. All cells are exactly the same size, square, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Each cell looks like it was taken on a different day, in a different place, by a different photographer. The camera angle, distance, table surface, background colour and light must change completely from cell to cell exactly as listed, and no two cells may share a table or background. All are real, candid food photos with natural colours, true texture and small imperfections. Keep the main food inside the middle 80% of its cell. No hands, no extra garnish, no glow, no plastic shine, no illustration or 3D render look.

Row 1, left to right:
1. Kadai Paneer: paneer cubes, thick capsicum and onion petals coated in a coarse red-brown masala with cracked coriander seeds, served in a small iron kadai. Camera: directly overhead, handles at a diagonal. Place: rusty red clay-plastered surface. Light: smoky warm light.
2. Veg Dum Biryani: layered biryani with chunks of carrot, beans, peas and cauliflower, some golden cashews, in a clay pot with a strip of the dough seal still on the rim. Camera: 45 degrees, spoonful in front of the pot. Place: indigo block-printed cloth. Light: late afternoon window light.
Row 2, left to right:
1. Egg Fried Rice: pale golden fried rice with soft irregular pieces of scrambled egg and spring onion, in a white bowl with a spoon. Camera: eye level, bowl in front of a tiled wall. Place: small white square tiles behind, steel counter. Light: clean cool daylight.
2. Veg Thali (Coastal): a round steel thali with a mound of rice, small bowls of yellow dal, coconut vegetable curry, beans stir-fry, pink sol kadhi, curd and a little pickle, with no bread or fried items. Camera: directly overhead, full thali in the frame. Place: laterite red stone floor with a banana leaf corner. Light: bright Konkan noon light.

Image shape: 1:1 square, highest resolution.
```

## 3. Restaurants

**`restaurants-1.png`**

```text
One image that is a contact sheet of 12 separate pictures in a strict grid of 4 columns and 3 rows. All cells are exactly the same size, square, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Every cell is a real interior photo by an architecture photographer, 28mm lens, eye level, available light, slightly lived-in, true materials and believable furniture. Any people are few, distant and out of focus. No signboards, no logos, no fantasy lighting, no illustration or 3D render look.

Row 1, left to right:
1. South Indian: an old Bengaluru-style darshini with a steel standing counter, a filter coffee station and a hot dosa griddle behind it
2. South Indian: a family tiffin room with dark wooden benches, marble-top tables, ceiling fans and stacked steel tumblers
3. South Indian: a bright modern South Indian cafe with white tiles, brass lamps and green potted plants by a window
4. South Indian: a banana-leaf meals hall with long tables, steel water jugs and morning light through tall windows
Row 2, left to right:
1. South Indian: a small corner tiffin shop seen from the footpath, open front, steel vessels and a cook at the griddle in the background
2. North Indian: a highway dhaba with brick walls, a clay tandoor, wooden charpai seating and warm bulbs at dusk
3. North Indian: a mid-range city restaurant with dark wood tables, copper serving bowls and maroon cushioned chairs
4. North Indian: a busy old Delhi eatery with large copper handis lined up at the front counter
Row 3, left to right:
1. North Indian: a calm haveli-style dining room with arches, printed cushions and brass jugs
2. North Indian: a small modern Punjabi kitchen with an open tandoor behind glass and simple steel stools
3. Biryani: a biryani shop counter with three huge sealed copper degs, cloth around the lids and stacked plates
4. Biryani: a no-frills Hyderabadi hall with marble tables, mirrors on the wall and ceiling fans

Image shape: 4:3 landscape, highest resolution.
```

**`restaurants-2.png`**

```text
One image that is a contact sheet of 12 separate pictures in a strict grid of 4 columns and 3 rows. All cells are exactly the same size, square, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Every cell is a real interior photo by an architecture photographer, 28mm lens, eye level, available light, slightly lived-in, true materials and believable furniture. Any people are few, distant and out of focus. No signboards, no logos, no fantasy lighting, no illustration or 3D render look.

Row 1, left to right:
1. Biryani: a dim, elegant Awadhi dining room with lattice screens and brass lamps
2. Biryani: a busy takeaway biryani kitchen seen over the counter, with clay handis on a steel shelf
3. Biryani: a simple family restaurant with green walls, wooden chairs and a large deg displayed near the entrance
4. Chinese: an Indo-Chinese restaurant with dark red walls, round tables and paper lanterns in warm light
Row 2, left to right:
1. Chinese: an open kitchen with a cook tossing noodles in a wok over a high flame, seen from the counter
2. Chinese: a small modern noodle bar with a long wooden counter, black stools and pendant lamps
3. Chinese: a street-side Chinese food van at night with steel woks, sauce bottles and a string of plain bulbs
4. Chinese: an old family-run Chinese dining room with lacquered chairs, a fish tank and tiled floor
Row 3, left to right:
1. Street Food: a clean chaat counter with glass jars of sev, steel bowls of chutney and a stack of puris
2. Street Food: a Mumbai-style pav bhaji stall in the evening with a huge flat tawa and piles of pav
3. Street Food: an indoor street food cafe with painted shutters, colourful metal stools and a tiled counter
4. Street Food: a kathi roll shop with a round griddle, eggs in a tray and wrapped rolls on the counter

Image shape: 4:3 landscape, highest resolution.
```

**`restaurants-3.png`**

```text
One image that is a contact sheet of 16 separate pictures in a strict grid of 4 columns and 4 rows. All cells are exactly the same size, 4:3 landscape, with straight, even, thin pure white gaps between them. Nothing crosses from one cell into another. No text, numbers or labels anywhere in the image. Every cell is a real interior photo by an architecture photographer, 28mm lens, eye level, available light, slightly lived-in, true materials and believable furniture. Any people are few, distant and out of focus. No signboards, no logos, no fantasy lighting, no illustration or 3D render look.

Row 1, left to right:
1. Street Food: a busy market lane food stall with a striped awning and a few people eating, seen from behind
2. Seafood: a coastal shack-style restaurant with cane chairs, blue shutters and an open side facing palm trees
3. Seafood: a neat seafood restaurant with fresh fish on crushed ice at the front counter
4. Seafood: a small Malvani home-style eatery with wooden tables, steel thalis and laterite stone walls
Row 2, left to right:
1. Seafood: a modern seafood grill with an open flame, pale wood and rope lamps
2. Seafood: a harbour-side family restaurant with blue and white tiles and large windows at sunset
3. Healthy: a bright salad cafe with a long counter of fresh vegetables in steel trays and pale wood shelves
4. Healthy: a quiet garden cafe with cane chairs, ceramic bowls and many plants
Row 3, left to right:
1. Healthy: a small millet kitchen with glass jars of grains on open shelves and a stone counter
2. Healthy: a minimal lunch bowl shop with white walls, a wooden bench and daylight from the street
3. Healthy: a sunny terrace cafe with linen shades, terracotta pots and wooden tables
4. Desserts: a traditional mithai shop with glass cases of Indian sweets and brass trays
Row 4, left to right:
1. Desserts: a small modern dessert bar with a marble counter, brownies under glass domes and soft light
2. Desserts: an old sweet shop with a large kadai of gulab jamun in syrup by the entrance
3. Desserts: a cosy bakery cafe with wooden shelves, pastel walls and cakes behind glass
4. Desserts: a kulfi and falooda parlour with checkered floor tiles, chrome stools and tall glasses

Image shape: 4:3 landscape, highest resolution.
```

## Which restaurant uses which photo

| Photo | Restaurants |
|---|---|
| South Indian 1 | Chaat Hub 1 (Bengaluru), Dosa Express 2 (Mumbai), Tiffin Hub 10 (Hyderabad), Masala Junction 18 (Chennai), Tadka Junction 29 (Pune) |
| South Indian 2 | Urban Co 26 (Mumbai), Chaat Darbar 34 (Hyderabad), Biryani Co 42 (Chennai), Tiffin Cafe 71 (Pune), Sweet Corner 85 (Bengaluru) |
| South Indian 3 | Dosa Darbar 58 (Hyderabad), Dragon Hub 66 (Chennai), Desi Kitchen 74 (Mumbai) |
| South Indian 4 | Spice House 64 (Hyderabad), Tiffin Junction 90 (Chennai), Dosa Junction 98 (Mumbai) |
| South Indian 5 | Green Hub 82 (Hyderabad), Coastal Point 114 (Chennai) |
| North Indian 1 | Dragon Express 9 (Delhi), Masala Kitchen 17 (Pune), Dosa Co 25 (Bengaluru), Tadka Junction 78 (Chennai) |
| North Indian 2 | Tadka Express 33 (Delhi), Dosa House 41 (Pune), Grill Co 43 (Bengaluru) |
| North Indian 3 | Chaat House 49 (Bengaluru), Desi Darbar 65 (Pune), Sweet Kitchen 81 (Delhi) |
| North Indian 4 | Tadka Cafe 73 (Bengaluru), Spice Express 89 (Pune), Spice Junction 105 (Delhi) |
| North Indian 5 | Dosa Junction 97 (Bengaluru), Coastal Kitchen 113 (Pune) |
| Biryani 1 | Royal Corner 4 (Hyderabad), Desi House 12 (Chennai), Green House 20 (Mumbai) |
| Biryani 2 | Urban Express 28 (Hyderabad), Sweet Kitchen 36 (Chennai), Chaat Corner 44 (Mumbai) |
| Biryani 3 | Urban Junction 52 (Hyderabad), Masala House 60 (Chennai), Masala Cafe 68 (Mumbai) |
| Biryani 4 | Tiffin Express 76 (Hyderabad), Tadka Point 84 (Chennai), Tiffin Co 116 (Mumbai) |
| Biryani 5 | Masala Point 100 (Hyderabad), Grill Darbar 108 (Chennai) |
| Chinese 1 | Royal Point 3 (Delhi), Desi Darbar 11 (Pune), Royal Co 19 (Bengaluru), Chaat Darbar 92 (Mumbai), Urban Point 120 (Chennai) |
| Chinese 2 | Sweet House 27 (Delhi), Dosa Point 35 (Pune), Dragon Hub 67 (Bengaluru) |
| Chinese 3 | Dosa Junction 51 (Delhi), Grill Cafe 59 (Pune), Sweet Junction 91 (Bengaluru) |
| Chinese 4 | Coastal Corner 75 (Delhi), Dragon Point 83 (Pune), Urban Point 115 (Bengaluru) |
| Chinese 5 | Masala Express 107 (Pune) |
| Street Food 1 | Tadka Junction 5 (Pune), Dosa Cafe 8 (Mumbai), Spice Junction 13 (Bengaluru), Dosa Cafe 21 (Delhi) |
| Street Food 2 | Urban Co 37 (Bengaluru), Chaat Corner 45 (Delhi), Spice Point 50 (Mumbai), Dosa Cafe 53 (Pune) |
| Street Food 3 | Royal Darbar 61 (Bengaluru), Dragon Kitchen 69 (Delhi), Green Cafe 77 (Pune) |
| Street Food 4 | Biryani Express 93 (Delhi), Dosa Darbar 101 (Pune), Urban Junction 109 (Bengaluru) |
| Street Food 5 | Dragon Corner 117 (Delhi) |
| Seafood 1 | Spice Kitchen 15 (Delhi), Spice Kitchen 16 (Hyderabad), Urban Darbar 24 (Chennai), Dosa Point 32 (Mumbai) |
| Seafood 2 | Tiffin Express 22 (Hyderabad), Chaat House 48 (Chennai), Tadka Cafe 56 (Mumbai), Coastal Co 99 (Delhi) |
| Seafood 3 | Sweet Express 40 (Hyderabad), Biryani Cafe 72 (Chennai), Sweet Point 80 (Mumbai) |
| Seafood 4 | Masala Express 88 (Hyderabad), Biryani Hub 96 (Chennai), Chaat Express 104 (Mumbai) |
| Seafood 5 | Coastal Corner 112 (Hyderabad) |
| Healthy 1 | Sweet House 6 (Chennai), Urban Kitchen 14 (Mumbai), Royal Kitchen 46 (Hyderabad), Tadka Co 57 (Delhi) |
| Healthy 2 | Green Express 30 (Chennai), Dosa Point 38 (Mumbai), Biryani Hub 70 (Hyderabad) |
| Healthy 3 | Tiffin Corner 54 (Chennai), Dragon Point 62 (Mumbai), Spice House 94 (Hyderabad) |
| Healthy 4 | Tadka Co 86 (Mumbai), Coastal Express 102 (Chennai), Tadka House 106 (Hyderabad) |
| Healthy 5 | Urban Darbar 110 (Mumbai), Biryani Corner 118 (Hyderabad) |
| Desserts 1 | Dosa Junction 7 (Bengaluru), Chaat Point 23 (Pune), Sweet Kitchen 39 (Delhi) |
| Desserts 2 | Biryani Express 31 (Bengaluru), Coastal Point 47 (Pune), Tiffin Darbar 63 (Delhi) |
| Desserts 3 | Desi Cafe 55 (Bengaluru), Dosa Co 87 (Delhi), Urban Express 95 (Pune) |
| Desserts 4 | Spice Kitchen 79 (Bengaluru), Sweet Co 111 (Delhi), Urban Kitchen 119 (Pune) |
| Desserts 5 | Green Cafe 103 (Bengaluru) |

## What each dish is made with

The app shows this on the menu. Every line was checked against the allergens in the dataset.

| Dish | Ingredients |
|---|---|
| Masala Dosa | rice, urad dal, potato, onion, mustard seeds, curry leaves, green chilli |
| Butter Chicken | chicken, tomato, butter, cream, ginger, garlic, kasuri methi |
| Veg Hakka Noodles | wheat noodles, cabbage, carrot, capsicum, spring onion, soy sauce |
| Pani Puri | semolina and wheat puris, potato, chickpeas, mint, tamarind, green chilli |
| Quinoa Salad | quinoa, almonds, cucumber, tomato, pomegranate, mint, lemon |
| Gulab Jamun | khoya, refined flour, sugar, cardamom, rose water |
| Mysore Masala Dosa | rice, urad dal, red chilli and garlic chutney, potato, onion, curry leaves |
| Hyderabadi Chicken Biryani | basmati rice, chicken, fried onion, mint, saffron, green chilli, whole spices |
| Fish Fry | fish, red chilli, turmeric, rice flour, lemon, curry leaves |
| Vada Pav | potato, gram flour, pav, garlic and peanut chutney, green chilli |
| Dal Makhani | black urad dal, rajma, butter, cream, tomato, garlic |
| Fruit Custard | milk, custard powder, apple, banana, grapes, pomegranate |
| Idli Sambar | rice, urad dal, toor dal, tomato, drumstick, tamarind, curry leaves |
| Paneer Butter Masala | paneer, tomato, butter, cream, cardamom, kasuri methi |
| Kung Pao Chicken | chicken, peanuts, dry red chilli, spring onion, garlic, soy sauce |
| Bhel Puri | puffed rice, gram flour sev, peanuts, onion, tomato, tamarind, coriander |
| Grilled Chicken Bowl | chicken breast, brown rice, broccoli, carrot, sweet corn, lemon, pepper |
| Chocolate Brownie | dark chocolate, butter, eggs, refined flour, cocoa, sugar |
| Medu Vada | urad dal, black pepper, curry leaves, green chilli, coconut chutney |
| Mutton Biryani | basmati rice, mutton, fried onion, mint, black cardamom, saffron |
| Schezwan Fried Rice | rice, Schezwan chilli and garlic sauce, carrot, beans, spring onion, soy sauce |
| Pav Bhaji | potato, tomato, peas, cauliflower, butter, pav, onion |
| Paneer Tikka Salad | paneer, lettuce, cucumber, capsicum, onion, lemon, tikka spices |
| Rasmalai | chenna, milk, saffron, cardamom, pistachios |
| Lemon Rice | rice, lemon, peanuts, mustard seeds, curry leaves, turmeric, green chilli |
| Rogan Josh | mutton, Kashmiri chilli, fennel, dry ginger, cardamom, cloves |
| Crab Masala | crab, onion, tomato, coconut, black pepper, garlic, curry leaves |
| Dabeli | pav, potato, dabeli masala, masala peanuts, pomegranate, tamarind, sev |
| Millet Khichdi | foxtail millet, moong dal, peas, turmeric, cumin, curry leaves |
| Peanut Chikki | peanuts, jaggery, cardamom |
| Rava Upma | roasted semolina, cashews, mustard seeds, curry leaves, green chilli, lemon |
| Aloo Paratha | wheat flour, potato, green chilli, coriander, butter |
| Egg Biryani | basmati rice, eggs, fried onion, mint, green chilli, whole spices |
| Veg Manchurian | cabbage, carrot, refined flour, garlic, ginger, soy sauce, spring onion |
| Chicken Kathi Roll | chicken, wheat paratha, egg, onion, green chilli, lime |
| Sprouts Chaat | moong sprouts, cucumber, tomato, pomegranate, lemon, coriander, chaat masala |
| Chettinad Chicken | chicken, coconut, black pepper, star anise, fennel, dry red chilli, curry leaves |
| Chole Bhature | chickpeas, refined flour, onion, tomato, dried amla, anardana |
| Paneer Biryani | basmati rice, paneer, curd, cashews, fried onion, mint, saffron |
| Chilli Paneer | paneer, capsicum, onion, green chilli, garlic, soy sauce |
| Prawn Curry | prawns, coconut milk, kokum, red chilli, turmeric, curry leaves |
| Jeera Rice | basmati rice, cumin seeds, bay leaf, coriander |
| Kadai Paneer | paneer, capsicum, onion, tomato, coriander seeds, dry red chilli |
| Veg Dum Biryani | basmati rice, carrot, beans, peas, cauliflower, cashews, mint, saffron |
| Egg Fried Rice | rice, eggs, spring onion, beans, soy sauce, white pepper |
| Veg Thali (Coastal) | rice, toor dal, seasonal vegetables, coconut, kokum, curd, buttermilk |
