#!/bin/bash
# plate + captions + audio -> renders/kabinet-6jan-final.mp4 (1080x1920, 30 fps)
cd "$(dirname "$0")/.."; D=$(grep -oP "DUR: \K[\d.]+" assets/story.js); [ -f assets/mix.wav ] || tools/mix.sh
ffmpeg -v error -y -i renders/plate.mp4 -i renders/caps.mov -i assets/mix.wav -filter_complex "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset medium -crf 17 -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -ar 48000 -t $D -movflags +faststart renders/kabinet-6jan-final.mp4
