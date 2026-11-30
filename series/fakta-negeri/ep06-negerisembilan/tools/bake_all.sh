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
# 1 opener: space -> Negeri Sembilan (lands at p 0.62)
b NAME=dive FROM="96,14" CENTER="101.95,2.75" ZSTART=1.9 ZEND=8.4 PITCH=30 DUR=6.0 PAN=0.4 HOLD=0.62
# 2 N9 -> the real roof of Masjid Sri Sendayan, tilted (last frame = mosque plate)
b NAME=mosque FROM="101.95,2.75" CENTER="101.8450,2.6847" ZSTART=8.4 ZEND=17.3 PITCH=55 BEARING=-20 DUR=5.0 PAN=0.35 HOLD=0.85
# 3 globe of the styles: Fes, Cairo, Istanbul, Baghdad, Beijing -> Sendayan
b NAME=styles FROM="101.8,2.7" CENTER="58,24" ZSTART=3.0 ZEND=2.55 PITCH=0 DUR=4.0 PAN=0.5 HOLD=0.6
# 4 Sendayan + Seremban 2 still (Masjid Hussain)
b NAME=twin CENTER="101.882,2.69" ZSTART=13.25 ZEND=13.25 DUR=0.034 HOLD=0
# 5 outro: all of Malaysia (still), then back out to space (ends on the opener's first frame)
# reused from ep05: b NAME=outro CENTER="109.0,4.2" ZSTART=5.05 ZEND=5.05 DUR=0.034 HOLD=0
# reused from ep05: b NAME=out FROM="109.0,4.2" CENTER="96,14" ZSTART=5.05 ZEND=1.9 PITCH=0 DUR=2.6 PAN=1 HOLD=1
for n in dive mosque styles twin outro out; do
  [ -f $OUT/$n.mp4 ] && cp $OUT/$n.mp4 $OUTD/; for j in $OUT/$n-shapes*.json; do [ -f $j ] && cp $j $OUTD/; done
done
ffmpeg -nostdin -y -loglevel error -i $OUT/frames-outro/f0000.png -q:v 2 $OUTD/outro.jpg
ffmpeg -nostdin -y -loglevel error -i $OUT/frames-dive/f$(printf %04d $(( $(ls $OUT/frames-dive | wc -l) - 1 ))).png -q:v 2 $OUTD/dive-last.jpg
ffmpeg -nostdin -y -loglevel error -i $OUT/frames-mosque/f$(printf %04d $(( $(ls $OUT/frames-mosque | wc -l) - 1 ))).png -q:v 2 $OUTD/mosque-last.jpg
ffmpeg -nostdin -y -loglevel error -i $OUT/frames-twin/f0000.png -q:v 2 $OUTD/twin.jpg
echo BAKE_DONE
