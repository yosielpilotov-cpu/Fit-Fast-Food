# Fit Fast Food video pipeline

Vertical 1080x1920, 30 fps, ~35-45 s, English. Brand: pink #E59FA2 on white, Poppins font, logo.png on the end card.
Core message: many "healthy" foods aren't; our meal preps are real ingredients, no additives and, above all, BALANCED.

- food.py: scenes + helpers (word-by-word pop captions with pink keyword pills, illustrations, meal-prep tray with VEGGIES/PROTEIN/CARBS tags, logo end card). Usage: `python3 food.py stills en 0:2 ...`, `python3 food.py video en 0 1 2 ...` (reads tl_en.json).
- F.CAP_PAGES (decoder.py `pages()`): word-synced captions from the ElevenLabs word timestamps, one sentence per page, bigger type. Preferred over the evenly paced `caps`. mix.py cue set for LD#4: `python3 mix.py en ld4`.
- tl.py: SEG = per-line (start, end) seconds from the narration (find with `ffmpeg -af silencedetect=noise=-40dB:d=0.18`, longest pauses = line breaks); writes tl_en.json and voice_en.wav. Expects en.mp3.
- mix.py: original upbeat music (104 BPM marimba/bass/clap/shaker) + pops/whooshes/dings/buzzer keyed to scene offsets + voice ducking -> audio_en.wav.
- decoder.py: set SERIES (episode number); make_decode(word, trans, extra, t0, t_tr, ctx) times the typing/translation to the narration; F.BEN_T0/BEN_DT time the meal-prep checklist; LANG question/follow add the comment-bait pill + "Follow for more Label Decoders" on the end card. Any number of scenes works (captions skip empty strings; tl.py lead/tail adapt).
- Final: concat scenes with -c copy, mux audio, libx264 crf 24 veryfast, AAC 192k, +faststart.

Ordering: meal preps are ordered ONLY on the website fitfastfood.us. Do NOT mention pick-up or delivery for now (user's request). Location: in front of Above & Beyond Fitness.
End line (spoken): "Fit Fast Food. Order your meal prep at fit fast food dot u s." End card: logo, "MEAL PREPS · MIAMI", "Order online" + fitfastfood.us pill, "In front of Above & Beyond Fitness", @miamifitfastfood.

## Format: DID YOU KNOW? (animated characters, series #1, #2, ...) — owner request 2026-12-19
didyouknow.py: one verified general-nutrition fact per video, told by an animated presenter (brand-pink "FFF" shirt) whose mouth is lip-synced to the narration loudness (voice_en.wav), plus mini-people crowds, props (oats, beans, berries, broccoli, icons), a second character (customer) with the meal-prep tray, captions at y=1500, and the logo end card with "What should we explain next?" + "Follow for more Did You Know". Render: `python3 tl.py && python3 didyouknow.py stills 0:3 ... / video 0 1 ...`, then `python3 mix.py en dyk1` (SFX cue set; `ld2`/`ld3` = Label Decoder #2/#3 cues).

## Main format: LABEL DECODER (series, numbered #1, #2, ...)
Instagram "ingredient-label translation" format: the video is a decoder. decoder.py has it:
- hook scene: an ingredient label + red "CAN'T PRONOUNCE IT?" banner, series tag "LABEL DECODER #N" at the top of every scene.
- decode scenes (make_decode): a zoomed label strip where the hidden ingredient is typed and scanned with a magnifier, an arrow, and a pink "= what it really is" translation card, plus a small visual (graph, chips, icon).
- a "same thing" scene for aliases (e.g. sugar's other names → "= SUGAR").
- the rule scene: "DON'T KNOW WHAT IT IS? → DON'T EAT IT." (user's core message: if you don't know what it is, don't eat it).
- then straight to the logo end card. NO meal-prep payoff scene (owner, 2026-12-20: "first inform, promote later"). F.S_meal stays in food.py for later sales videos.
Prefer HIDDEN, harmless-sounding ingredients over famous ones (user's request). Keep wording accurate; the "don't eat it" rule is presented as a rule of thumb, not a scientific claim.
Brand slogans from the site you can use: "Eat clean. Live fit. No excuses." / "Your week, fully fueled." / "Tasty. Healthy. Fast."

Narration: ElevenLabs voice Bonnie (2W2xusOcCwn9c7fnu1IO), model eleven_v4, 1 take.

## 3D film version (film3d/, made on owner request 2026-12-21: "best quality possible")
Own three.js code rendered with headless Chrome (no GPU needed, ~0.8 s per frame). `film3d/film.js` holds the pink studio set, props (mug, creamer bottle with a real ingredient label, magnifier with a live zoom, glasses, sugar, 3D text) and one shot per scene; `make.sh` renders, then concat f3_s0..4 + dc_s5 (end card) + audio_en.wav at crf 19. Plan each shot first: movement (wind-up, landing), light (one bright hero), camera (one eased move), sound (material sounds on the exact contact frame, music hush before the payoff; cue set `ld4-3d` in mix.py). Keep props above y=1300 so captions stay clear.
The third-party "Director" skill (mahaanconsulting.com) inspired the method; its program was not run and none of its code is stored here.

## Kinetic 3D cut (film3d/film_k.js, owner request 2026-12-21; current best quality)
Same 3D set, re-directed with the kinetic-cut-video, hook-writer, short-form-video-script and instagram-reels-publishing skills. `make_k.sh` builds it (~10 min). Rules that worked:
- Storyboard first (storyboard.md): shot lengths, framing, colour flood and word entrance must all vary. 16 shots in 27 s.
- The approved music is exactly 110 BPM and starts on a beat: put every cut and key spoken word on that grid (voice_k.py moves each phrase), and a material sound on every hit (mix_k.py).
- Honest hook readable with sound off on frame 0; the last 0.3 s dissolves into frame 0 so the Reel loops.
- Instagram safe zone: nothing important above y=250 or below y=1570.
- Real motion blur (sub-frame renders) only where things move fast; flash, colour split and punch only on hits.
- Finish with the skill's QA report (still time per shot, sound at each cut).
kit.js = reusable props and helpers for the next episodes.

### LD#5 files (2026-12-22, first calmer-pace episode): template for the next ones
film_ld5.js + index_ld5.html (sets window.DATA) + voice_ld5.py (auto-places each phrase's key word on the beat/half-beat with >=0.32 s of air, merges spelled letters like "E. D. T. A." into one caption word; needs words_ld5.json = ElevenLabs word timestamps) + mix_ld5.py + make_ld5.sh + storyboard_ld5.md. `PAGE=index_ld5.html node render_k.mjs still ...` renders stills; `NOCAP=1` hides captions (cover). New reusable kit.js props: stream(col), makeLabel({front, rows}) for any wrap label, dressingBottle(L), labelY(b, py), magnifier() with .aim(x, y, z, bottle), saladBowl(), vial(), bacterium(col), kitchenRoom()/kitchen().

### Situational backgrounds (owner, 2026-12-21; applies to every new episode)
The food is shown in the place where people really meet it; the coffee creamer is in a coffee shop. Build that place in 3D for each episode: protein bar or shake = gym, salad dressing = home kitchen, deli turkey = sandwich counter, cereal = breakfast table, yogurt = supermarket fridge, etc.
- How: write a room like `cafeRoom()` in kit.js, pass it to `backdrop(room, bulbs)` (renders once and blurs it like a real lens, with bokeh on the lamps), then `place(tex, {bx})` gives a wooden table with the room behind. `cafe()` is ready to reuse. Shift `bx` per shot so each angle shows another part of the room.
- Where: hook, product and label shots happen in the place. The ingredient reveals and the rule stay on plain palette colours, so the reveal pops.
- Keep 4-6 recognisable objects of the place visible above the product (cafe: espresso machine, shelves, chalkboard, stools), low camera (direction y 0.1-0.35) so the room shows. No real brands, logos or readable shop names.
- Put some palette colours in the room (teal wall, pink and mango stools) so place and studio shots belong together.

### Colour palette (owner, 2026-12-21: "expand the palette a bit more")
`PAL` in kit.js: pink, mint, lilac, peach, sky, mango, cream, berry, plum (use `set(...PAL.mint)`).
- Brand pink #E59FA2 stays the anchor: keyword pills, series tag, main prop and end card.
- One colour per idea, not per cut: shots about the same thing share a colour. 5-7 set colours per video, and the mix changes from episode to episode.
- Take the colour from the food when there is one (oil = mango, water = sky, milk = cream); otherwise pick the one that makes the prop stand out (pink bottle on mint or lilac).
- Never a prop on its own colour (white mugs on peach, not pink ones). Red is only for warnings, green only for "yes/label claims".
- The rule scene gets the strongest colour (berry); plum is for one dark moment at most.

### Pace (owner, 2026-12-21: LD#4 kinetic felt "too fast, but we can test it")
From LD#5 on, same 3D look but calmer: 9-12 shots in 28-34 s, most shots 2-3.5 s, none under 1.5 s. Every on-screen word stays readable for at least 1.2 s after it lands. Leave 0.3-0.5 s of air between spoken phrases. At most 4-5 hard hits (flash + shake) per video; other cuts are clean, on the beat. Hold the "= what it really is" reveal at least 2 s.
LD#4 kinetic (16 shots, 27 s) is the fast test: compare its watch time with later episodes when the owner shares numbers.

## Topics done
- 2026-12-18 | Label Decoder #1: maltodextrin, natural flavors, azodicarbonamide, sugar aliases | videos/label-decoder-1.mp4
- 2026-12-18 | Healthy or Not (granola bars, flavored yogurt, fat-free, bottled smoothies) | videos/healthy-or-not.mp4
- 2026-12-19 | Label Decoder #2: "uncured" deli turkey (cultured celery powder = natural nitrite source, carrageenan, processed meat/WHO) | videos/label-decoder-2.mp4
- 2026-12-19 | Did You Know #1: fiber (fewer than 1 in 10 US adults get enough; 21-38 g/day; full, regular, cholesterol) | videos/did-you-know-1-fiber.mp4
- 2026-12-20 | Label Decoder #3: "low sugar" protein bar (maltitol = sugar alcohol: gas/bloating/laxative effect in some people; chicory root fiber = added fiber, can cause gas) | videos/label-decoder-3-protein-bar.mp4 (re-cut without the meal-prep scene, 30 s)
- 2026-12-21 | Label Decoder #4: coffee creamer (often no cream: water, sugar, vegetable oil; sodium caseinate = milk protein, allowed in "non-dairy" per 21 CFR 101.4(d); dipotassium phosphate = mineral salt, anti-curdling) | videos/label-decoder-4-coffee-creamer.mp4 (flat) and videos/label-decoder-4-coffee-creamer-3d.mp4 (3D) and videos/label-decoder-4-coffee-creamer-kinetic.mp4 (kinetic 3D cut, 27 s) and videos/label-decoder-4-coffee-creamer-cafe.mp4 (same cut + wider palette + coffee-shop background: the CURRENT REFERENCE)

- 2026-12-22 | Label Decoder #5: bottled salad dressing (calcium disodium EDTA = preservative that binds metals so the oil doesn't go rancid, FDA max 75 ppm in dressings; same compound as the lead-poisoning drug edetate calcium disodium; xanthan gum = thickener made by bacterial fermentation of sugar) | videos/label-decoder-5-salad-dressing.mp4 (calmer 3D cut, 9 shots, 33 s, kitchen backdrop)

## Viral playbook (from analysing @seedoilscout, 595K followers, and other viral food-label creators, Dec 2026)
Their top reels: 12.8M (real fish-farm footage, hook "Name a food worse than…"), 1.2M (oil being poured, caption "text this to your friend when they ask for lunch at…"), 1.1M (comedy song parody), 369K (leaked kitchen footage of a chain restaurant's grills). Common patterns, applied to Fit Fast Food:
1. ONE food or ingredient per video, one big reveal (not a list). 20-35 s.
2. Hook names something people eat every week (protein bars, "healthy" smoothies, salad dressing, a chain-restaurant bowl, deli turkey) — generic categories only, NEVER brand names.
3. "Behind the curtain": show how it's really made / what's really in it. Contrast with how WE make it (real ingredients, cooked fresh, balanced).
4. Huge word-by-word captions in the middle of the screen (sound-off viewing), with keyword highlights.
5. Comment bait without misinformation: end with a question ("What should we decode next? 👇") or "Name a 'healthy' food that isn't".
6. Share bait in the caption: "Send this to the friend who thinks ___ is healthy".
7. Occasional humour / meme formats break the pattern.
8. Clear CTA to our solution: fitfastfood.us.
Do NOT copy their claims (many seed-oil claims are disputed by dietitians); copy the format only, keep facts verified.

## What we CAN and CANNOT say about Fit Fast Food (confirmed by the owner, Dec 2026)
CAN say (true):
- "We don't cook with oil." Food is cooked on griddles and pans; oil is only used raw, as a salad condiment.
- "Spices and vegetables for flavor" — mostly spices instead of bottled sauces/dressings.
- "Ingredients you can read", "Balanced for your goals", macro-balanced meal preps.
- Macros (owner, 2026-12-20): each meal is balanced at ~35 g protein, 15 g fat, 45 g carbs (≈455 kcal). Older site figure: ~156 g protein / ~2,090 kcal per full day, 5 meals.
- Power Bars (Maria's original recipe): oats, grass-fed protein powder, water, nuts, dates, dark chocolate; no added sugar, no seed oils, no artificial flavors, no preservatives (as stated on fitfastfood.us).
CANNOT say:
- "Zero additives" / "no additives" for meal preps in general: ingredients are bought at the supermarket and some (protein powder, cheese, almond milk, tamari) may contain additives.
- "No dressings at all": the poke bowl has a tamari sesame dressing.
- Pick-up or delivery (for now).
- Anything against nonstick/Teflon grills (we use griddles).
Signature items to feature: Maria's Morning Glow overnight oats, Ivan's Morning Bulk, Greek Gains yogurt bowl, Power Blend / Banana Beast / Tropical Lift smoothies, Poke & Go bowl (tuna, beef tenderloin or chicken), Raw Avocado Toast (raw tuna), Lean Bite Street sandwich, Power Bars & Power Bites, fresh juices, Max Lift Espresso / Latte Gains coffees. Full menu: fitfastfood.us.

## Music
Use pipeline/music_track.mp3 (ElevenLabs Music, approved by the owner): convert it to music_track.wav (44.1 kHz mono) next to mix.py and mix.py uses it automatically instead of the synth (looped/trimmed to the video, fade out). Keep the pops/dings/whoosh SFX on top.

## Current goal (owner, Dec 2026): INFORM, not sell
For now the videos are educational. No promos, discounts, order deadlines or hard-sell lines. No meal-prep payoff scene for now (owner, 2026-12-20); keep only the brand end card (logo + fitfastfood.us), and add a soft "Follow for more Label Decoders" on screen. Sales-focused marketing will come later.
