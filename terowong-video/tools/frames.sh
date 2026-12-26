#!/bin/bash
# frames.sh outdir w h t1 t2 ... : film stills, split over 4 browsers
O=$1; W=$2; H=$3; shift 3; mkdir -p $O; cd "$(dirname "$0")/.."; T=("$@"); for k in 0 1 2 3; do A=(); for ((i=k;i<${#T[@]};i+=4)); do A+=("$O/f_${T[i]}.jpg" "film.draw(${T[i]})"); done; [ ${#A[@]} -gt 0 ] && node tools/shot.mjs "${A[@]}" -- $W $H 2>&1 | grep -v "ReadPixels\|^load\|calls" & done; wait
