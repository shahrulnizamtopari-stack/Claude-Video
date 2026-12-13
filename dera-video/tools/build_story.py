#!/usr/bin/env python3
"""Transcript -> assets/story.js: beat times (T), scene cuts and readout caption groups (spelling fixed).
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

# ASR spelling -> what the voice says
FIX = {"jam.": "jam.", "bapak": "bapa", "Bapak": "Bapa", "diajel": "di Ajil,", "hulu": "Hulu", "terengganu.": "Terengganu.",
       "sabtu,": "Sabtu,", "diperut.": "di perut.", "kenceng,": "kencing", "shabu,": "syabu,", "bawa": "bawah",
       "yaitu": "iaitu", "seksyen": "Seksyen", "talian": "Talian", "kasih,": "Kasih,", "kenceng": "kencing"}
JOIN = {("di", "pukul"): "dipukul"}
_W = []
for w in W:
    t = w["text"].strip()
    if _W and (_W[-1]["text"], t) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], t)], "end": w["end"]}; continue
    _W.append({"text": t, "start": w["start"], "end": w["end"], "raw": t})
words = [{"t": FIX.get(w["text"], w["text"]), "s": round(w["start"], 3), "e": round(w["end"], 3), "raw": w["raw"]} for w in _W]

def at(text, n=1):
    c = 0
    for w in words:
        if w["raw"].lower().strip(".,?") == text.lower().strip(".,?"):
            c += 1
            if c == n: return w["s"]
    raise SystemExit(f"word not found: {text} #{n}")

T = {k: at(*v) if isinstance(v, tuple) else at(v) for k, v in {
    "j13": "13", "itu": "Itu", "budak1": "budak", "empat": "4", "didakwa1": "didakwa", "dipukul": "di",
    "jumaat": "Jumaat", "lapan": "8", "malam1": "malam,", "ajil": "diajel", "hulu": "hulu",
    "suspek": "Suspek", "didakwa2": ("didakwa", 2), "menumbuk": "menumbuk", "memijak": "memijak", "perut": "perut",
    "belakang": "belakangnya", "mengetuk": "mengetuk", "batu": "batu",
    "semua": "Semua", "depan": "depan", "kakak": "kakaknya,", "t13": ("13", 2), "tahun13": ("tahun.", 1),
    "sepanjang": "Sepanjang", "menangis": "menangis", "pagi": "Pagi", "dibawa": "dibawa", "hospital": "hospital.",
    "kira2": ("kira-kira", 2), "pukul9": "9,", "disahkan": "disahkan", "meninggal": "meninggal",
    "bedah": "Bedah", "ususnya": "ususnya", "terputus": "terputus,", "hentakan": "hentakan", "diperut": "diperut.",
    "bapak2": ("bapak", 2), "t32": "32", "ditahan": "ditahan", "ujian": "Ujian", "positif": "positif", "shabu": "shabu,",
    "dua": "dua", "rekod": "rekod", "dadah": "dadah.",
    "kes": ("kes", 2), "seksyen": "seksyen", "s302": "302,", "bunuh": "bunuh.", "siasatan": "Siasatan", "berjalan": "berjalan.",
    "kalau": "Kalau", "lebam": "lebam,", "takut": "takut", "menangis2": ("menangis", 2), "jangan": "jangan", "diam": "diam.",
    "telefon": "Telefon", "talian": "talian", "n15999": "15999.", "satu": "Satu", "nyawa": "nyawa."}.items()}
T["dipukul"] = next(w["s"] for w in words if w["t"] == "dipukul")
END_VO = words[-1]["e"]
T["end_vo"] = END_VO
DUR = round(END_VO + 2.5, 2)

CUTS = {"s1": 0.0, "s2": round(T["jumaat"] - 0.08, 2), "s3": round(T["suspek"] - 0.1, 2), "s4": round(T["semua"] - 0.08, 2),
        "s5": round(T["sepanjang"] - 0.1, 2), "s6": round(T["bedah"] - 0.1, 2), "s7": round(T["bapak2"] - 0.1, 2),
        "s8": round(T["kes"] - 0.1, 2), "s9": round(T["kalau"] - 0.1, 2), "end": DUR}

# readout caption groups: <= 24 chars, split at sentence end, then commas, then balanced; never end on a weak word
MAXC = 24
WEAK = {"di", "ke", "dan", "yang", "dengan", "untuk", "dia", "ada", "boleh", "dari"}
L = lambda ws: len(" ".join(x["t"] for x in ws))
def split_bal(ws):
    if L(ws) <= MAXC or len(ws) == 1: return [ws]
    best = min(range(1, len(ws)), key=lambda k: max(L(ws[:k]), L(ws[k:])) + (8 if ws[k-1]["t"].lower() in WEAK else 0))
    return split_bal(ws[:best]) + split_bal(ws[best:])
sents, cur = [], []
for i, w in enumerate(words):
    cur.append(w); nxt = words[i + 1] if i + 1 < len(words) else None
    if nxt is None or re.search(r"[.?]$", w["t"]) or nxt["s"] - w["e"] > 0.45:
        sents.append(cur); cur = []
groups = []
for snt in sents:
    if L(snt) <= MAXC: groups.append(snt); continue
    clauses, c = [], []
    for w in snt:
        c.append(w)
        if w["t"].endswith(","): clauses.append(c); c = []
    if c: clauses.append(c)
    pack = []
    for cl in clauses:
        if pack and L(pack + cl) <= MAXC: pack = pack + cl
        else:
            if pack: groups.extend(split_bal(pack))
            pack = cl
    if pack: groups.extend(split_bal(pack))
# merge tiny groups into the previous one when it still fits
k = 1
while k < len(groups):
    if L(groups[k]) <= 8 and L(groups[k - 1] + groups[k]) <= MAXC + 2 and not re.search(r"[.?]$", groups[k - 1][-1]["t"]):
        groups[k - 1] += groups.pop(k)
    else: k += 1
caps = []
for k, g in enumerate(groups):
    a = max(0.1, g[0]["s"] - 0.05)
    nxt = groups[k + 1][0]["s"] - 0.05 if k + 1 < len(groups) else DUR - 0.3
    b = min(g[-1]["e"] + 0.6, nxt) if k + 1 < len(groups) else nxt
    caps.append({"a": round(a, 3), "b": round(b, 3), "w": [{"t": w["t"], "at": w["s"]} for w in g]})

js = "// generated by tools/build_story.py — do not edit by hand\n"
js += f"export const DURATION = {DUR};\nexport const VO_LEN = 61.68;\n"
js += "export const T = " + json.dumps(T) + ";\n"
js += "export const CUT = " + json.dumps(CUTS) + ";\n"
js += "export const CAPS = " + json.dumps(caps, ensure_ascii=False) + ";\n"
open(os.path.join(ROOT, "assets", "story.js"), "w").write(js)
json.dump({"T": T, "CUT": CUTS, "DUR": DUR}, open(os.path.join(ROOT, "assets", "beats.json"), "w"))
for c in caps: print(f'{c["a"]:6.2f}-{c["b"]:6.2f}  ' + " ".join(w["t"] for w in c["w"]))
print("DURATION", DUR, "CUTS", CUTS)
