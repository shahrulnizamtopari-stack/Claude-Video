#!/usr/bin/env bash
# usage: boards/snap.sh <outDir> <times,..> [<times,..> ...]   parallel snapshots -> <outDir>/sheet.jpg
O=$1; shift; mkdir -p "$O"; for g in "$@"; do timeout 170 npx --yes hyperframes@0.9.6 snapshot --at "$g" --no-end --keep --timeout 120000 --output "$O" 2>&1 | grep -iE "error|fail" & done; wait
python3 - "$O" <<'P'
import glob,re,sys; from PIL import Image
O=sys.argv[1]; f=sorted(glob.glob(O+'/at-*.png'),key=lambda p:float(re.search(r'at-([\d.]+)s',p)[1])); n=min(6,len(f)); c=Image.new('RGB',(n*340,((len(f)+n-1)//n)*604))
for i,p in enumerate(f): c.paste(Image.open(p).convert('RGB').resize((340,604)),(i%n*340,i//n*604))
c.save(O+'/sheet.jpg',quality=88)
P
