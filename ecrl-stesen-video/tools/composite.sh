#!/usr/bin/env bash
# Final = clean plate (3D, map, cards, sound) + transparent captions layer. Captions can change without re-rendering the 3D.
#   plate:    render a copy of the project whose index.html is plate.html -> renders/plate_raw.mp4
#   captions: render a copy of the project whose index.html is captions.html, --format mov -> renders/captions.mov
# usage: tools/composite.sh <name>
set -e
D=56.0
tools/remix_audio.sh renders/plate_raw.mp4 renders/$1_clean_1080x1920.mp4 $D
ffmpeg -y -v error -i renders/$1_clean_1080x1920.mp4 -i renders/captions.mov -filter_complex "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]" -map "[v]" -map 0:a -c:v libx264 -preset medium -crf 17 -c:a copy -t $D -movflags +faststart renders/$1_final_1080x1920.mp4
