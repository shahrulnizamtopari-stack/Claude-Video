#!/usr/bin/env bash
# Black frames, or a picture stuck for 2.5 s or more (2D text scenes hold still for up to 2 s by design). Fails loudly if the check itself cannot run. usage: framecheck.sh film.mp4
L=$(ffmpeg -hide_banner -nostats -i "$1" -an -vf "scale=270:480,blackdetect=d=0.1:pix_th=0.03,freezedetect=n=-60dB:d=2.5" -f null - 2>&1) || { echo "CHECK DID NOT RUN: $1"; echo "$L" | tail -3; exit 2; }
H=$(echo "$L" | grep -E "black_start|freeze_(start|duration)"); echo "$(basename "$1"): ${H:-no black or frozen frames}"
