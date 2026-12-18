# Fit Fast Food video pipeline

Vertical 1080x1920, 30 fps, ~35-45 s, English. Brand: pink #E59FA2 on white, Poppins font, logo.png on the end card.
Core message: many "healthy" foods aren't; our meal preps are real ingredients, no additives and, above all, BALANCED.

- food.py: scenes + helpers (word-by-word pop captions with pink keyword pills, illustrations, meal-prep tray with VEGGIES/PROTEIN/CARBS tags, logo end card). Usage: `python3 food.py stills en 0:2 ...`, `python3 food.py video en 0 1 2 ...` (reads tl_en.json).
- tl.py: SEG = per-line (start, end) seconds from the narration (find with `ffmpeg -af silencedetect=noise=-40dB:d=0.18`, longest pauses = line breaks); writes tl_en.json and voice_en.wav. Expects en.mp3.
- mix.py: original upbeat music (104 BPM marimba/bass/clap/shaker) + pops/whooshes/dings/buzzer keyed to scene offsets + voice ducking -> audio_en.wav.
- Final: concat scenes with -c copy, mux audio, libx264 crf 24 veryfast, AAC 192k, +faststart.

Ordering: meal preps are ordered ONLY on the website fitfastfood.us. Do NOT mention pick-up or delivery for now (user's request). Location: in front of Above & Beyond Fitness.
End line (spoken): "Fit Fast Food. Order your meal prep at fit fast food dot u s." End card: logo, "MEAL PREPS · MIAMI", "Order online" + fitfastfood.us pill, "In front of Above & Beyond Fitness", @miamifitfastfood.

## Main format: LABEL DECODER (series, numbered #1, #2, ...)
Instagram "ingredient-label translation" format: the video is a decoder. decoder.py has it:
- hook scene: an ingredient label + red "CAN'T PRONOUNCE IT?" banner, series tag "LABEL DECODER #N" at the top of every scene.
- decode scenes (make_decode): a zoomed label strip where the hidden ingredient is typed and scanned with a magnifier, an arrow, and a pink "= what it really is" translation card, plus a small visual (graph, chips, icon).
- a "same thing" scene for aliases (e.g. sugar's other names → "= SUGAR").
- the rule scene: "DON'T KNOW WHAT IT IS? → DON'T EAT IT." (user's core message: if you don't know what it is, don't eat it).
- the meal-prep balance scene ("Ingredients you can read / Balanced for your goals / Zero additives") and the logo end card.
Prefer HIDDEN, harmless-sounding ingredients over famous ones (user's request). Keep wording accurate; the "don't eat it" rule is presented as a rule of thumb, not a scientific claim.
Brand slogans from the site you can use: "Eat clean. Live fit. No excuses." / "Your week, fully fueled." / "Tasty. Healthy. Fast."

Narration: ElevenLabs voice Bonnie (2W2xusOcCwn9c7fnu1IO), model eleven_v4, 1 take.

## Topics done
- 2026-12-18 | Label Decoder #1: maltodextrin, natural flavors, azodicarbonamide, sugar aliases | videos/label-decoder-1.mp4
- 2026-12-18 | Healthy or Not (granola bars, flavored yogurt, fat-free, bottled smoothies) | videos/healthy-or-not.mp4
