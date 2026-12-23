#!/usr/bin/env bash
# plate + captions layer + audio -> renders/final.mp4 (re-run after changing only the captions: node tools/render.cjs renders/caps.mov 1 caps)
set -e
ffmpeg -y -v error -i renders/plate.mp4 -i renders/caps.mov -filter_complex "[0:v][1:v]overlay=format=auto,format=yuv420p[v]" -map "[v]" -c:v libx264 -preset medium -crf 17 -maxrate 24M -bufsize 48M -color_primaries bt709 -color_trc bt709 -colorspace bt709 renders/comp.mp4
bash tools/remix_music.sh renders/comp.mp4 renders/harga-mengundi-final.mp4 58.8
