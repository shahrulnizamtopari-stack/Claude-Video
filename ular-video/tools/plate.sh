#!/bin/bash
# plate.sh [jobs] : full-size clean plate, one fresh browser per shot (keeps memory low), jobs at a time. Safe to stop and restart.
cd "$(dirname "$0")/.."; mkdir -p renders/log
node -e 'import("./assets/timing.js").then(({CUTS,DUR})=>CUTS.forEach(([n,a],i)=>console.log(n,a,(CUTS[i+1]||[0,DUR])[1])))' | xargs -P "${1:-4}" -L 1 bash -c 'node tools/render.mjs renders/plate 1080 1920 30 0 1 $1 $2 > renders/log/$0 2>&1 || echo "FAILED $0"'
ls renders/plate | grep -c jpg$
