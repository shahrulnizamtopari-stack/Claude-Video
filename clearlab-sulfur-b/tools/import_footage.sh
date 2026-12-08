#!/usr/bin/env bash
# Re-creates assets/footage/*.mp4 from the original uploads (dir given as $1).
# Re-encodes to 1080x1920 @30 fps with a keyframe every 0.4 s so HyperFrames seeks cleanly.
# B-roll pam/buih/bilas/botol is shared with version A: copied from ../clearlab-sulfur/assets/footage.
set -euo pipefail
SRC="${1:?usage: tools/import_footage.sh <folder with the original mp4s>}"
cd "$(dirname "$0")/.."; mkdir -p assets/footage
enc() { ffmpeg -v error -y -i "$1" -vf "scale=1080:1920:flags=lanczos,fps=30" -c:v libx264 -preset slow -crf 16 -g 12 -keyint_min 12 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart "assets/footage/$2.mp4"; }
enc "$SRC"/*Man_discussing_skin_mites*.mp4          th1
enc "$SRC"/*Man_holding_pump_bottle_00dc7dc2*.mp4   thX
enc "$SRC"/*Man_holding_pump_bottle_505a6bcd*.mp4   thY
enc "$SRC"/*Man_holding_bottle_and_pointing*.mp4    th4
enc "$SRC"/*Mite_wriggles_on_skin_surface*.mp4      br_mite
enc "$SRC"/*Demodex_mites_in_hair_follicle*.mp4     br_folikel
enc "$SRC"/*Man_sleeping_in_bedroom*.mp4            br_tidur
enc "$SRC"/*Macro_photography_of_human_skin*.mp4    br_pori
for c in br_pam br_buih br_bilas br_botol; do cp ../clearlab-sulfur/assets/footage/$c.mp4 assets/footage/; done
# last talking head + 1.0 s freeze so the CTA holds after the final word
ffmpeg -v error -y -i assets/footage/th4.mp4 -vf "tpad=stop_mode=clone:stop_duration=1.0" -an -c:v libx264 -preset slow -crf 16 -g 12 -keyint_min 12 -pix_fmt yuv420p -movflags +faststart assets/footage/th4_hold.mp4
echo done
