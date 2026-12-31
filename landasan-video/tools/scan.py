#!/usr/bin/env python3
"""scan.py plate_dir fps [sheet.jpg] : looks at every frame for black, frozen and single odd frames (one frame unlike both neighbours).
Every time listed under 'odd' must be opened and looked at before the video goes out."""
import sys, os; from concurrent.futures import ProcessPoolExecutor
import numpy as np; from PIL import Image
D, FPS = sys.argv[1], float(sys.argv[2]); F = sorted(f for f in os.listdir(D) if f.endswith('.jpg'))
def load(f):
    im = Image.open(os.path.join(D, f)); im.draft('L', (270, 480)); return np.asarray(im.convert('L').resize((54, 96)), np.float32)
if __name__ == '__main__':
    N = [int(f[:-4]) for f in F]; miss = sorted(set(range(N[0], N[-1] + 1)) - set(N))
    with ProcessPoolExecutor(4) as p: A = list(p.map(load, F, chunksize=40))
    d = [float(np.abs(A[i] - A[i - 1]).mean()) for i in range(1, len(A))]; T = lambda i: round(N[i] / FPS, 2)
    odd = [i for i in range(1, len(A) - 1) if min(d[i - 1], d[i]) > 6 and np.abs(A[i + 1] - A[i - 1]).mean() < min(d[i - 1], d[i]) * .5]
    print('frames', len(F), 'missing', miss[:10]); print('dark', [T(i) for i, a in enumerate(A) if a.mean() < 12]); print('frozen', [T(i + 1) for i, x in enumerate(d) if x < .02]); print('odd', [T(i) for i in odd])
    if len(sys.argv) > 3 and odd:
        S = Image.new('RGB', (3 * 300, min(len(odd), 8) * 533))
        for r, i in enumerate(odd[:8]):
            for c in range(3): S.paste(Image.open(os.path.join(D, F[i - 1 + c])).resize((300, 533)), (c * 300, r * 533))
        S.save(sys.argv[3], quality=90)
