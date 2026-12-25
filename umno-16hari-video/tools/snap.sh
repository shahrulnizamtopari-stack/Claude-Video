#!/bin/bash
# snapshot at given times -> one labelled contact sheet: tools/snap.sh out.jpg 1.0,2.0,...
npx -y hyperframes@0.9.6 snapshot --at "$2" > /dev/null 2>&1
d=$(ls -td .hyperframes/artifacts/snapshots/*/ | head -1)
python3 - "$d" "$1" <<'P'
import sys,glob,re
from PIL import Image
fs=sorted(glob.glob(sys.argv[1]+'frame-*.png')); n=5; w,h=400,711
r=-(-len(fs)//n); s=Image.new('RGB',(n*w,r*h))
for i,f in enumerate(fs): s.paste(Image.open(f).convert('RGB').resize((w-6,h-6)),((i%n)*w,(i//n)*h))
s.save(sys.argv[2],quality=88)
P
