#!/bin/sh
# Label Decoder #5 (salad dressing), calmer 3D cut: ~10 min on 2 CPU cores. Needs voice_ld5.mp3 + words_ld5.json (ElevenLabs take) and ../music_track.wav.
set -e
cd "$(dirname "$0")"; [ -d node_modules ] || npm i
cp /usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf . ; cp ../logo.png .
python3 voice_ld5.py; python3 mix_ld5.py
export PAGE=index_ld5.html
node render_k.mjs video 0 470 ld5a.mp4 & node render_k.mjs video 470 998 ld5b.mp4; wait
ffmpeg -y -i ld5a.mp4 -i ld5b.mp4 -i audio_ld5.wav -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0,format=yuv420p[v];[2:a]loudnorm=I=-14:TP=-1.2[a]" -map "[v]" -map "[a]" -ar 48000 -c:v libx264 -crf 18 -preset slow -r 30 -c:a aac -b:a 256k -movflags +faststart -shortest ld5.mp4
NOCAP=1 node render_k.mjs still 0.6   # cover: hook frame without captions -> st_00.60.jpg
