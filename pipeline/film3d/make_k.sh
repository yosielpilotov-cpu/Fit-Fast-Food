#!/bin/sh
# Kinetic 3D cut: ~10 min on 2 CPU cores. Needs voice_k.mp3 (ElevenLabs take) and ../music_track.wav.
set -e
cd "$(dirname "$0")"; [ -d node_modules ] || npm i
cp /usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf . ; cp ../logo.png .
python3 voice_k.py; python3 mix_k.py
node render_k.mjs video 0 380 k1.mp4 & node render_k.mjs video 380 818 k2.mp4; wait
ffmpeg -y -i k1.mp4 -i k2.mp4 -i audio_k.wav -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0,format=yuv420p[v];[2:a]loudnorm=I=-14:TP=-1.2[a]" -map "[v]" -map "[a]" -ar 48000 -c:v libx264 -crf 17 -preset slow -r 30 -c:a aac -b:a 256k -movflags +faststart -shortest out.mp4
