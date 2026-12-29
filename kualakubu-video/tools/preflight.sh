#!/bin/bash
# trial run on a few moments: ONLY="28.7 36.1" ; short trial of part 3: RANGE="28 30"
# preflight.sh outdir : MUST pass before a full 1080p render. Then open the sheets and look.
#  1 camera height   2 three full-size stills per shot: whole.jpg, and crop_*.jpg at 100 % (stripes, slivers, blur only show here)
#  3 the whole film, all 30 frames a second, very small: finds one-frame faults that stills and slower previews miss
O=$(realpath -m "$1"); cd "$(dirname "$0")/.."; mkdir -p "$O"
node tools/ground.mjs | grep -v ReadPixels | tee "$O/ground.txt"
T=$(sed -n 's/^TIMES //p' "$O/ground.txt"); [ -z "$T" ] && { echo "ground.mjs failed"; exit 1; }
bash tools/frames.sh "$O/st" 1080 1920 ${ONLY:-$T}
python3 - "$O" <<'P'
import sys, os; from PIL import Image; O = sys.argv[1]; L = sorted(os.listdir(O + '/st'), key=lambda f: float(f[2:-4])); print(len(L), 'stills')
c = 12; r = -(-len(L) // c); W = Image.new('RGB', (c * 165, r * 293))
for i, f in enumerate(L): W.paste(Image.open(f'{O}/st/{f}').resize((165, 293), Image.LANCZOS), (i % c * 165, i // c * 293))
W.save(O + '/whole.jpg', quality=90)
for p in range(0, len(L), 8):  # one crop left of centre, one right of it, full size
    S = Image.new('RGB', (4 * 480, 2 * 480))
    for i, f in enumerate(L[p:p + 8]): S.paste(Image.open(f'{O}/st/{f}').crop([(40, 700, 520, 1180), (560, 200, 1040, 680), (560, 1100, 1040, 1580)][(p + i) % 3]), (i % 4 * 480, i // 4 * 480))
    S.save(f'{O}/crop_{p // 8:02d}.jpg', quality=92)
P
[ -n "$ONLY" ] && [ -z "$RANGE" ] && exit; for k in 0 1 2 3; do node tools/render.mjs "$O/small" 180 320 30 $k 4 $RANGE > "$O/log$k" 2>&1 & done; wait; python3 tools/scan.py "$O/small" 30 "$O/odd.jpg" | tee "$O/scan.txt"
