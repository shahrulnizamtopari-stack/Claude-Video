#!/bin/sh
# tools/all.sh outdir : all 19 stills in two parallel batches + contact sheet
cd "$(dirname "$0")/.." && export NODE_PATH=$(npm root -g) && mkdir -p "$1"
timeout 170 node tools/stills.cjs "$1" 1 2 3 4 5 6 7 8 9 10 > "$1/a.log" 2>&1 & timeout 170 node tools/stills.cjs "$1" 11 12 13 14 15 16 17 18 19 > "$1/b.log" 2>&1 & wait
grep -hvE "^[0-9]+ [0-9]+ms$" "$1/a.log" "$1/b.log"; python3 tools/sheet.py "$1" "$1/sheet.jpg" 7 280
