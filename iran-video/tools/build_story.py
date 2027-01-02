#!/usr/bin/env python3
"""Aligns the known script (SCRIPT.md, one-paragraph version) to the whisper transcript -> assets/story.js.
Captions show the script's own spelling; whisper only supplies the times."""
import json, os, re, difflib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(ROOT + "/assets/transcript.json")); W = d if isinstance(d, list) else d["words"]
script = open(ROOT + "/SCRIPT.md").read().split("## Versi satu perenggan (untuk rakam VO)")[1].split()
n = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
W = [w for w in W if n(w["text"])]
A, B = [n(x) for x in script], [n(w["text"]) for w in W]
S = [None] * len(A); E = [None] * len(A)
def sim(a, b): return difflib.SequenceMatcher(None, a, b).ratio()
# global alignment
import functools
m, k = len(A), len(B); D = [[0.0] * (k + 1) for _ in range(m + 1)]; P = [[0] * (k + 1) for _ in range(m + 1)]
for i in range(1, m + 1): P[i][0] = 1
for j in range(1, k + 1): P[0][j] = 2
for i in range(1, m + 1):
    for j in range(1, k + 1):
        s = sim(A[i - 1], B[j - 1]); c = [(D[i - 1][j - 1] + (s if s > .55 else -.4), 0), (D[i - 1][j], 1), (D[i][j - 1], 2)]
        D[i][j], P[i][j] = max(c, key=lambda x: x[0])
i, j = m, k; miss = []
while i or j:
    p = P[i][j]
    if p == 0:
        if sim(A[i - 1], B[j - 1]) > .55: S[i - 1], E[i - 1] = W[j - 1]["start"], W[j - 1]["end"]
        i -= 1; j -= 1
    elif p == 1: i -= 1
    else: j -= 1
i = 0
while i < m:
    if S[i] is not None: i += 1; continue
    j = i
    while j < m and S[j] is None: j += 1
    a = E[i - 1] if i else 0.05; b = S[j] if j < m else W[-1]["end"]; L = sum(len(A[q]) + 1 for q in range(i, j)); t = a
    miss.append((" ".join(script[i:j]), round(a, 2), round(b, 2)))
    for q in range(i, j): dt = (b - a) * (len(A[q]) + 1) / L; S[q] = t; t += dt; E[q] = t
    i = j
print("interpolated:", miss)
KEY = set("belum bom jatuh iran mashhad israel axios mojtaba terbunuh disahkan kimia nuklear cnn kalendar demokrat kongres kebetulan bukti hormuz perlima sembilan puluh dolar emas tentu belas peratus ancaman masa komen".split())
# whisper drifts after pauses: snap phrase starts to the real end of the silence before them, stretch words in between
import subprocess, bisect
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", ROOT + "/assets/vo-orig.wav", "-af", "silencedetect=n=-38dB:d=0.13", "-f", "null", "-"], capture_output=True, text=True).stderr
ev = re.findall(r"silence_(start|end): ([\d.]+)", log); sil = []
for k_, v in ev:
    v = float(v)
    if k_ == "start":
        if sil and v - sil[-1][1] < .05: sil[-1][1] = None
        else: sil.append([v, None])
    else: sil[-1][1] = v
ends = [b_ for a_, b_ in sil if b_]; anc = [(0, ends[0])]; last = ends[0]
for q in range(1, len(script)):
    if q == 1 or not re.search(r"[.,…?!:]$", script[q - 1]): continue  # q=1: no pause after "Khamis,"
    c = [x for x in ends if last + .2 < x and S[q] - .3 <= x <= S[q] + .95]
    last = min(c, key=lambda x: abs(x - S[q])) if c else max(S[q], last + .2); anc.append((q, last))
    if abs(last - S[q]) > .25: print("snap", script[q], round(S[q], 2), "->", round(last, 2))
vend = [a_ for a_, b_ in sil if a_ > S[-1]]; END = max(E[-1], 72.95)
S2 = S[:]
for (q0, n0), (q1, n1) in zip(anc, anc[1:] + [(len(script), END)]):
    o0 = S[q0]; o1 = S[q1] if q1 < len(script) else E[-1]
    for q in range(q0, q1): S2[q] = n0 + (S[q] - o0) * (n1 - n0) / max(.01, o1 - o0)
S = S2; E = [S[q + 1] for q in range(len(S) - 1)] + [END]
words = [{"t": t, "s": round(S[q], 3), "e": round(E[q], 3)} for q, t in enumerate(script)]
groups, cur = [], []
txt = lambda g: " ".join(x["t"] for x in g)
for w in words:
    if cur and len(txt(cur + [w])) > 33: groups.append(cur); cur = []
    cur.append(w)
    if re.search(r"[.…?!:]$", w["t"]) or (w["t"].endswith(",") and len(txt(cur)) > 12): groups.append(cur); cur = []
if cur: groups.append(cur)
WEAK = {"di", "ke", "dan", "yang", "dari", "pada", "kat", "tak", "ini", "beberapa", "satu", "dua", "kira-kira", "sembilan", "puluh", "belas", "penggunaan", "tertinggi", "senjata"}
for q in range(len(groups) - 1):
    while len(groups[q]) > 1 and groups[q][-1]["t"].lower() in WEAK and len(txt([groups[q][-1]] + groups[q + 1])) < 38: groups[q + 1].insert(0, groups[q].pop())
q = 1
while q < len(groups):
    if len(txt(groups[q])) <= 9 and len(txt(groups[q - 1] + groups[q])) <= 30 and not re.search(r'[.?…]$', groups[q-1][-1]['t']): groups[q - 1] += groups.pop(q)
    else: q += 1
caps = [{"a": round(g[0]["s"] - .08, 3), "b": round(groups[q + 1][0]["s"] - .08 if q + 1 < len(groups) else g[-1]["e"] + 1, 3),
         "w": [{"t": w["t"], "at": w["s"], "k": int(n(w["t"]) in KEY)} for w in g]} for q, g in enumerate(groups)]
def at(t, c=1):
    for w in words:
        if n(w["t"]) == t:
            c -= 1
            if not c: return w["s"]
    raise SystemExit("not found " + t)
SPEC = """khamis keputusan jumaat bom amerika serentak tehran isfahan tapi pelik mashhad lebih israel:2 kenapa menurut mojtaba pemimpin bapanya terbunuh
nasib belum2=belum:2 disahkan kenapa2=kenapa:2 trump2=trump:2 kimia nuklear tapi2=tapi:2 cnn kimia2=kimia:2 terdekat skrg=sekarang:2 kalendar tiga demokrat mereka kebetulan peluang
bukti kenapa3=kenapa:3 selat hormuz perlima sebelum2=sebelum:2 brent sembilan jadi tentu mac jatuh2=jatuh:2 belas korang ancaman2=ancaman:2 masa komen"""
T = {}
for s in SPEC.split():
    name, _, r = s.partition("="); r = r or name; w, _, c = r.partition(":"); T[name.split(":")[0]] = at(w, int(c or 1))
T["end_vo"] = words[-1]["e"]; DUR = round(T["end_vo"] + 3.0, 2)
open(ROOT + "/assets/story.js", "w").write("// generated by tools/build_story.py\nexport const DURATION = %s;\nexport const T = %s;\nexport const CAPS = %s;\n" % (DUR, json.dumps(T), json.dumps(caps, ensure_ascii=False)))
h = open(ROOT + "/index.html").read()
h = re.sub(r'(id="(?:root|world|ui|sfx)"[^>]*data-duration=")[\d.]+', lambda x: x.group(1) + str(DUR), h); open(ROOT + "/index.html", "w").write(h)
for c in caps: print(f'{c["a"]:6.2f}', " ".join(("*" if w["k"] else "") + w["t"] for w in c["w"]))
print(T, DUR)
