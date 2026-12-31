#!/bin/bash
# tools/sheet.sh out.png t1 t2 ...  -> contact sheet (6 per row) of index.html, 3 browsers at once
cd "$(dirname "$0")/.."; out=$1; shift; d=$(mktemp -d); a=("$@"); n=${#a[@]}
for w in 0 1 2; do l=(); for ((i=w;i<n;i+=3)); do l+=("${a[i]}"); done; [ ${#l[@]} -gt 0 ] && node tools/stills.cjs $d/s "${l[@]}" & done; wait
python3 - "$d" "$out" <<'P'
import sys,glob,os
from PIL import Image,ImageDraw
fs=sorted(glob.glob(sys.argv[1]+"/s-*.jpg"),key=lambda f:float(os.path.basename(f)[2:-4])); n=len(fs); W=Image.new("RGB",(6*340,((n+5)//6)*604))
for i,f in enumerate(fs):
    W.paste(Image.open(f).resize((336,598)),(i%6*340,i//6*604)); ImageDraw.Draw(W).text((i%6*340+4,i//6*604+4),os.path.basename(f)[2:-4],fill="lime")
W.save(sys.argv[2])
P
