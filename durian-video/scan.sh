#!/usr/bin/env bash
# scan.sh [step]: every Nth frame of every shot, tiny, with the overlay -> renders/scanN.png
cd "$(dirname "$0")"; n=${1:-8}; i=1; a=(); for L in 84 72 64 88 74 62 58 69 69 94 36; do a+=("$i:$(seq -s, 0 $n $((L-1)))"); i=$((i+1)); done
./stills.sh renders/scan 20 6 "${a[@]}" > renders/scan.log; venv/bin/python finish_film.py renders/scan 2 'renders/scan%d.png'
