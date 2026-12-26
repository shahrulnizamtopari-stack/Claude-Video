#!/usr/bin/env bash
# tools/sheet.sh out.jpg cols t1 t2 ...  -> contact sheet of 540x960 stills (3 browsers in parallel)
out=$1; cols=$2; shift 2; d=$(mktemp -d); a=("$@"); n=${#a[@]}; k=$(( (n+2)/3 ))
for i in 0 1 2; do s=("${a[@]:$((i*k)):$k}"); [ ${#s[@]} -gt 0 ] && node tools/stills.cjs $d/s "${s[@]}" & done; wait
i=0; for t in "${a[@]}"; do mv "$d/s-$t.jpg" "$d/$(printf %03d $i).jpg"; i=$((i+1)); done
ffmpeg -v error -y -i $d/%03d.jpg -vf "scale=${W:-400}:-1,tile=${cols}x$(( (n+cols-1)/cols )):padding=6:color=white" -frames:v 1 $out; rm -r $d
