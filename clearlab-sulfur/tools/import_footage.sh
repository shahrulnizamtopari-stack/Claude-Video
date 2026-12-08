#!/usr/bin/env bash
# Re-creates assets/footage/*.mp4 from the original uploads (dir given as $1).
# Re-encodes to 1080x1920 @30 fps with a keyframe every 0.4 s so HyperFrames seeks cleanly.
set -euo pipefail
SRC="${1:?usage: tools/import_footage.sh <folder with the original mp4s>}"
cd "$(dirname "$0")/.."; mkdir -p assets/footage
enc() { ffmpeg -v error -y -i "$1" -vf "scale=1080:1920:flags=lanczos,fps=30" -c:v libx264 -preset slow -crf 16 -g 12 -keyint_min 12 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart "assets/footage/$2.mp4"; }
enc "$SRC"/*Man_talking_about_skin_issues*.mp4     th1_hook
enc "$SRC"/*Man_holding_sulfur_bottle*.mp4         thA
enc "$SRC"/*Man_holding_yellow_pump_bottle*.mp4    thB
enc "$SRC"/*Man_holding_soap_bottle*.mp4           thC
enc "$SRC"/*Man_scratching_neck_and_arm*.mp4       br_garu
enc "$SRC"/*Soap_sitting_in_soap_dish*.mp4         br_sabun
enc "$SRC"/*Man_dispensing_liquid_soap*.mp4        br_pam
enc "$SRC"/*Man_lathering_soap_in_shower*.mp4      br_buih
enc "$SRC"/*Water_rinsing_foam_from_shoulder*.mp4  br_bilas
enc "$SRC"/*Yellow_pump_bottle_on_tile*.mp4        br_botol

# last talking head + 1.2 s freeze so the CTA holds after the final word
ffmpeg -v error -y -i assets/footage/thB.mp4 -vf "tpad=stop_mode=clone:stop_duration=1.2" -an -c:v libx264 -preset slow -crf 16 -g 12 -keyint_min 12 -pix_fmt yuv420p -movflags +faststart assets/footage/thB_hold.mp4
echo done
