#!/bin/sh
# From pipeline/: after tl.py, `python3 mix.py en ld4-3d` and `python3 decoder.py video 5` (end card). ~8 min on 2 CPU cores.
set -e
cd "$(dirname "$0")"; [ -d node_modules ] || npm i
cp /usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf .
(cd .. && python3 -c "import json,decoder as d,food as F; json.dump({'pages':F.CAP_PAGES,'keys':F.LANG['en']['keys'],'tl':json.load(open('tl_en.json'))},open('film3d/data.json','w'))")
node render.mjs video 0 1 4 & node render.mjs video 2 3; wait
