#!/usr/bin/env python3
"""python3 tools/stills.py outdir width height [id:fraction ...] : one still per shot with its text on top. Two 3D processes and the text run side by side."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = os.path.join(R, "v1"); out, W, H = os.path.abspath(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
F = {str(i): .75 for i in range(1, 33)}; F.update({"1": .3, "3": .84, "4": .86, "8": .9, "9": .9, "14": .7, "19": .7, "18": .5, "20": .5, "22": .42, "24": .8, "27": .9, "14": .62, "26": .5, "28": .5, "30": .55, "31": .5, "32": .4})
for a in sys.argv[4:]:
    k, _, f = a.partition(":"); F[k] = float(f or F[k])
ids = [a.split(":")[0] for a in sys.argv[4:]] or list(F); raw = os.path.join(out, "raw"); os.makedirs(raw, exist_ok=True)
env = {**os.environ, "NODE_PATH": subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()}
T = dict(l.split() for l in subprocess.run(["node", "-e", "import(process.argv[1]).then(m=>m.CUTS.forEach((c,i)=>{const f=JSON.parse(process.argv[2])[c[0]],b=m.CUTS[i+1]?.[1]??m.DUR;console.log(c[0],(c[1]+(b-c[1])*f).toFixed(1))}))", V + "/assets/timing.js", __import__("json").dumps(F)], capture_output=True, text=True).stdout.splitlines())
run = lambda c: subprocess.run(c, cwd=V, env=env, capture_output=True, text=True)
jobs = [["node", "tools/stills.cjs", raw, str(W), str(H), *[f"{k}:{F[k]}" for k in ids[i::3]]] for i in (0, 1, 2)] + [["node", "tools/overlay.mjs", raw, "t:" + ",".join(T[k] for k in ids)]]
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(run, [j for j in jobs if len(j) > 4 or "overlay" in j[1]]):
        for l in (r.stdout + r.stderr).splitlines():
            if re.search("ERR|FAIL|Error", l): print(l[:300])
for k in ids:
    im = Image.open(f"{raw}/{k}.jpg").convert("RGBA"); im.alpha_composite(Image.open(f"{raw}/o_{float(T[k]):05.1f}.png").convert("RGBA").resize(im.size, Image.LANCZOS)); im.convert("RGB").save(f"{out}/{k}.jpg", quality=90)
for n in range(0, len(ids), 12):
    q = ids[n:n + 12]; s = Image.new("RGB", (6 * 330, -(-len(q) // 6) * 587))
    for i, k in enumerate(q): s.paste(Image.open(f"{out}/{k}.jpg").resize((330, 587)), (i % 6 * 330, i // 6 * 587))
    s.save(f"{raw}/sheet{n // 12}.jpg", quality=90)
