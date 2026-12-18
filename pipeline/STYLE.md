# Fit Fast Food video pipeline

Vertical 1080x1920, 30 fps, ~35-45 s, English. Brand: pink #E59FA2 on white, Poppins font, logo.png on the end card.
Core message: many "healthy" foods aren't; our meal preps are real ingredients, no additives and, above all, BALANCED.

- food.py: scenes + helpers (word-by-word pop captions with pink keyword pills, illustrations, meal-prep tray with VEGGIES/PROTEIN/CARBS tags, logo end card). Usage: `python3 food.py stills en 0:2 ...`, `python3 food.py video en 0 1 2 ...` (reads tl_en.json).
- tl.py: SEG = per-line (start, end) seconds from the narration (find with `ffmpeg -af silencedetect=noise=-40dB:d=0.18`, longest pauses = line breaks); writes tl_en.json and voice_en.wav. Expects en.mp3.
- mix.py: original upbeat music (104 BPM marimba/bass/clap/shaker) + pops/whooshes/dings/buzzer keyed to scene offsets + voice ducking -> audio_en.wav.
- Final: concat scenes with -c copy, mux audio, libx264 crf 24 veryfast, AAC 192k, +faststart.

Narration: ElevenLabs voice Bonnie (2W2xusOcCwn9c7fnu1IO), model eleven_v4, 1 take.

## Topics done
- 2026-12-18 | Healthy or Not (granola bars, flavored yogurt, fat-free, bottled smoothies) | videos/healthy-or-not.mp4
