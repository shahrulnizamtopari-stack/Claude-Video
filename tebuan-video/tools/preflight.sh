#!/bin/bash
# preflight.sh outdir : three full-size stills per shot; whole.jpg plus crops at 100 %. Look at all of them before the long render.
O=$(realpath -m "$1"); cd "$(dirname "$0")/.."; mkdir -p "$O/st"
L=$(node -e 'import("./assets/timing.js").then(({CUTS,DUR})=>{console.log(CUTS.flatMap(([n,a],i)=>{const e=(CUTS[i+1]||[0,DUR])[1]-a;return [0.08,0.5,0.93].map(f=>n+":"+(e*f).toFixed(2))}).join(" "))})')
for k in 0 1 2 3; do node tools/shot.mjs "$O/st" 1080 1920 $(echo $L | tr ' ' '\n' | awk -v k=$k 'NR%4==k' | paste -sd,) > "$O/log$k" 2>&1 & done; wait
