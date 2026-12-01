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
# 1 opener: space -> Sabah (lands at p 0.62, last frame = Sabah plate for the 3D lift)
b NAME=dive FROM="96,14" CENTER="116.75,5.35" ZSTART=1.9 ZEND=8.0 PITCH=20 DUR=6.0 PAN=0.4 HOLD=0.62
# 2 Sabah -> Mount Kinabalu, tilted (last frame = quake plate with the epicentre)
b NAME=kina FROM="116.75,5.35" CENTER="116.60,6.06" ZSTART=8.0 ZEND=12.4 PITCH=50 BEARING=15 DUR=5.0 PAN=0.35 HOLD=0.85
# 3 outro + out reused from ep06 (centre 109.0,4.2, zoom 5.05)
for n in dive kina; do
  [ -f $OUT/$n.mp4 ] && cp $OUT/$n.mp4 $OUTD/; for j in $OUT/$n-shapes*.json; do [ -f $j ] && cp $j $OUTD/; done
done
ffmpeg -nostdin -y -loglevel error -i $OUT/frames-dive/f$(printf %04d $(( $(ls $OUT/frames-dive | wc -l) - 1 ))).png -q:v 2 $OUTD/dive-last.jpg
ffmpeg -nostdin -y -loglevel error -i $OUT/frames-kina/f$(printf %04d $(( $(ls $OUT/frames-kina | wc -l) - 1 ))).png -q:v 2 $OUTD/kina-last.jpg
echo BAKE_DONE
