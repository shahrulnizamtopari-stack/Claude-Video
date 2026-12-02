#!/usr/bin/env bash
# Bakes every satellite map shot for this episode (Esri World Imagery via MapLibre, see tools/bake-basemap.mjs).
# Run from a folder that has puppeteer-core installed: BAKEDIR=<that folder> tools/bake_all.sh
set -e
EP=$(cd "$(dirname "$0")/.." && pwd); OUTD=$EP/assets/maps; mkdir -p $OUTD
cp $EP/tools/bake-basemap.mjs $BAKEDIR/; cd $BAKEDIR
export CHROME=${CHROME:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}
export SHAPES=$EP/maps-src/shapes.json OUT=$BAKEDIR/out-$(basename $EP) PROJECTION=globe FPS=30
mkdir -p $OUT
b() { env "$@" node bake-basemap.mjs 2>&1 | grep -v "s/frame"; }
# 1 opener: space -> Melaka (last frame = Melaka plate for the 3D lift, fall shockwave, red/orange ink)
b NAME=dive FROM="96,14" CENTER="102.32,2.28" ZSTART=1.9 ZEND=10.2 PITCH=20 DUR=6.0 PAN=0.4 HOLD=0.62
# 2 globe still: Goa -> Melaka voyage arrow
b NAME=voyage CENTER="88,9" ZSTART=3.2 ZEND=3.2 DUR=0.034 HOLD=0
# 3 Melaka -> St Paul's Hill / Porta de Santiago, tilted (last frame = city plate)
b NAME=city FROM="102.32,2.28" CENTER="102.2494,2.1917" ZSTART=10.2 ZEND=15.6 PITCH=50 BEARING=0 DUR=5.0 PAN=0.35 HOLD=0.85
# 4 outro + out reused from ep06 (centre 109.0,4.2, zoom 5.05)
for n in dive voyage city; do
  [ -f $OUT/$n.mp4 ] && cp $OUT/$n.mp4 $OUTD/; for j in $OUT/$n-shapes*.json; do [ -f $j ] && cp $j $OUTD/; done
done
ffmpeg -nostdin -y -loglevel error -i $OUT/frames-dive/f$(printf %04d $(( $(ls $OUT/frames-dive | wc -l) - 1 ))).png -q:v 2 $OUTD/dive-last.jpg
ffmpeg -nostdin -y -loglevel error -i $OUT/frames-city/f$(printf %04d $(( $(ls $OUT/frames-city | wc -l) - 1 ))).png -q:v 2 $OUTD/city-last.jpg
ffmpeg -nostdin -y -loglevel error -i $OUT/frames-voyage/f0000.png -q:v 2 $OUTD/voyage.jpg
echo BAKE_DONE
