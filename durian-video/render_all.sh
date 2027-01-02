#!/usr/bin/env bash
# render_all.sh: every shot at 540x960, two at a time. Safe to run again: finished frames are skipped. Each finished shot is also kept as plates/sNN.mp4
cd "$(dirname "$0")"; export BLENDER_USER_RESOURCES=$PWD/assets/buser; mkdir -p renders/film plates
one() { L=$2; n=$(printf %02d $1); if [ -f plates/s$n.mp4 ] && [ "$(ls renders/film/s${n}_*.png 2>/dev/null | wc -l)" = 0 ]; then ffmpeg -v error -i plates/s$n.mp4 -start_number 0 renders/film/s${n}_%04d.png; fi
  venv/bin/python film.py $1 --pct 50 --spp 26 2>&1 | grep --line-buffered -E "FRAME|rror|line [0-9]+, in" >> renders/film.log
  [ "$(ls renders/film/s${n}_*.png | wc -l)" = $L ] && ffmpeg -v error -y -framerate 24 -start_number 0 -i renders/film/s${n}_%04d.png -c:v libx264 -crf 8 -preset slow -pix_fmt yuv444p plates/s$n.mp4 && echo "DONE $1" >> renders/film.log; }
export -f one; printf '%s\n' "1 84" "5 74" "2 72" "3 64" "4 88" "6 62" "7 58" "11 36" "9 69" "8 69" "10 94" | xargs -P 2 -L 1 bash -c 'one $0 $1'
