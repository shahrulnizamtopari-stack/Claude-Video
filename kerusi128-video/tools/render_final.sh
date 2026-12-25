#!/usr/bin/env bash
# Two-layer final: clean plate + transparent captions, then composite. Run it in the background (about 15-20 min).
# usage: tools/render_final.sh <name> <workDir>
#   SKIP_PLATE=1     only the captions changed: re-render captions and composite (about 5 min)
#   SKIP_CAPTIONS=1  only the picture changed
#   PLATE_ARGS="--start 0 --end 2"  a short test piece
set -e
N=${1:?name}; W=${2:?work dir}; P="$PWD"; mkdir -p renders "$W/plate" "$W/caps/assets"; python3 tools/build.py; python3 tools/make_sfx.py
if [ -z "$SKIP_PLATE" ]; then cp -r assets compositions hyperframes.json package.json "$W/plate/"; cp layers/plate.html "$W/plate/index.html"
  (cd "$W/plate"; npx --yes hyperframes@0.9.6 render --quality delivery --workers 4 $PLATE_ARGS --output "$P/renders/plate_raw.mp4" > ../plate.log 2>&1) & A=$!; fi
if [ -z "$SKIP_CAPTIONS" ]; then cp -r assets/lib "$W/caps/assets/"; cp -r compositions hyperframes.json package.json "$W/caps/"; cp layers/captions.html "$W/caps/index.html"
  (cd "$W/caps"; npx --yes hyperframes@0.9.6 render --format mov --workers 1 --output "$P/renders/captions.mov" > ../caps.log 2>&1) & B=$!; fi
[ -n "$A" ] && wait $A; [ -n "$B" ] && wait $B
tools/composite.sh "$N"; ls -la "renders/$N"_*.mp4
