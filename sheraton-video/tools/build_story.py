#!/usr/bin/env python3
"""Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

FIX = {"Mahadir": "Mahathir", "Mahadir.": "Mahathir.", "PI": "Piai", "Amno": "UMNO", "Amno,": "UMNO,", "Pas": "PAS", "bersatu": "Bersatu", "bersatu,": "Bersatu,",
       "Kem": "kem", "Agung": "Agong", "istana": "Istana", "negara.": "Negara.", "match,": "Mac,", "Ismael": "Ismail", "penghianatan": "pengkhianatan",
       "Yasin.": "Yassin.", "komen": "Komen", "kamar.": "kat bawah.", "lagi,": "lagi?", "ahad,": "Ahad,", "Undi": "undi", "Keluar": "keluar", "Kelapan.": "kelapan.",
       "perlembagaan": "Perlembagaan", "ke-9.": "kesembilan.", "langkah": "Langkah", "Bersatu,": "Bersatu", "rakyat.": "rakyat?"}
FIXAT = {80.2: "Sabtu,"}  # same token elsewhere must stay ("Satu," at 21.8)
JOIN = {}
_W = []
for w in W:
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    _W.append(dict(w))
W = _W
DROP = set()
DISPLAY = {}
KEY = {"runtuh.", "tujuh", "pilihan", "raya", "2018,", "menang.", "Anwar.", "punca.", "ditetapkan.", "terpulang", "PKR", "berpecah,", "Azmin", "Ali.", "Melayu.",
       "Piai", "Muafakat", "Nasional.", "Sheraton.", "Langkah", "jawatan.", "11", "majoriti.", "sejarah.", "221", "Muhyiddin", "Yassin.", "kelapan.", "18", "kesembilan.",
       "anti", "lompat", "parti.", "bantah.", "kerusi.", "sah", "pengkhianatan", "Komen", "bawah."}
words = []
for i, w in enumerate(W):
    t = w["text"]
    if t in DROP:
        words[-1]["e"] = w["end"]; continue
    t = FIXAT.get(round(w["start"], 1), FIX.get(t, t)); t = DISPLAY.get(t, t)
    words.append({"t": t, "s": round(w["start"], 3), "e": round(w["end"], 3), "i": i})

def key(w):
    return w["t"] in KEY

# group: split at sentence ends, then commas, max ~24 chars per group
groups, cur = [], []
def flush():
    global cur
    if cur: groups.append(cur); cur = []
for w in words:
    cand = " ".join(x["t"] for x in cur + [w])
    if cur and len(cand) > 26: flush()
    cur.append(w)
    if re.search(r"[.…?!”]$", w["t"]) or (w["t"].endswith(",") and len(" ".join(x["t"] for x in cur)) > 12): flush()
flush()
# never end a group on a weak word
WEAK = {"Kalau", "Menteri", "Pulau", "Tun", "Tan", "Sri", "Hotel", "Ahli", "Perdana", "temu", "di", "ke", "dan", "yang", "dari", "untuk", "satu", "ada", "tak", "kod", "supaya", "salah"}
for k in range(len(groups) - 1):
    while groups[k] and groups[k][-1]["t"] in WEAK and len(groups[k]) > 1:
        groups[k + 1].insert(0, groups[k].pop())

# merge tiny groups (one short word) into the previous group when it still fits
k = 1
while k < len(groups):
    txt = lambda g: " ".join(x["t"] for x in g)
    if (len(groups[k]) == 1 or len(txt(groups[k])) <= 8) and len(txt(groups[k - 1] + groups[k])) <= 30:
        groups[k - 1] += groups.pop(k)
    else:
        k += 1

caps = []
for k, g in enumerate(groups):
    a = g[0]["s"] - 0.08
    b = groups[k + 1][0]["s"] - 0.08 if k + 1 < len(groups) else g[-1]["e"] + 1.2
    caps.append({"a": round(a, 3), "b": round(b, 3), "w": [{"t": w["t"].replace(",", "").replace(".", "") if False else w["t"],
                 "at": w["s"], "k": 1 if key(w) else 0} for w in g]})

def at(text, n=1):
    c = 0
    for w in words:
        if w["t"].lower().strip(".,?:…!\u201c\u201d") == text.lower().strip(".,?:…!\u201c\u201d"):
            c += 1
            if c == n: return w["s"]
    raise SystemExit(f"word not found: {text} #{n}")

def tw(t):  # beat = the word that starts nearest to t (times read off the transcript)
    return min(words, key=lambda w: abs(w["s"] - t))["s"]
B = {"hotel": 1.6, "pj": 2.1, "runtuh": 4.9, "tujuh": 5.9, "perdana": 7.6, "tanpa": 9.0, "ingat": 10.8, "y2018": 11.9, "ph": 12.8, "menang": 13.9, "tunm": 14.4,
     "janji": 16.7, "anwar": 18.6, "tapi": 19.1, "tiga": 20.7, "p1": 21.8, "tarikh": 22.1, "ditetapkan": 23.9, "duahari": 25.0, "terpulang": 28.4, "p2": 30.0,
     "berpecah": 30.6, "kemanwar": 31.4, "lawan": 32.1, "azmin": 32.8, "p3": 34.0, "melayu": 35.1, "kalah": 36.0, "piai": 37.1, "umno": 38.1, "bergabung": 39.0,
     "muafakat": 39.9, "bersatu": 41.8, "hilangmelayu": 43.6, "ahad": 45.1, "feb23": 45.5, "pemimpin": 48.3, "sheraton": 52.1, "netizen": 53.7, "langkah": 55.0,
     "esok": 56.6, "runtuh2": 57.6, "tunm2": 59.5, "letak": 60.0, "bersatu2": 61.1, "azmin2": 63.2, "n11": 63.9, "kerajaan": 66.4, "n22": 67.2, "hilang": 68.6,
     "majoriti": 69.0, "lepas": 70.1, "sejarah": 72.7, "agong": 73.6, "n221": 74.7, "seorang": 77.2, "istana": 78.7, "sabtu": 80.2, "umumkan": 81.2,
     "muhyiddin": 82.8, "esok2": 84.6, "mac1": 85.2, "angkat": 86.6, "kelapan": 88.5, "tapi2": 89.3, "n18": 91.9, "umno2": 92.9, "tarik": 93.3, "ismail": 94.8,
     "ke9": 97.4, "hasil": 98.1, "y2022": 99.6, "luluskan": 101.5, "anti": 102.9, "bantah": 104.4, "sekarang": 106.3, "hilangk": 109.3, "kerusi": 109.7,
     "jadi": 110.8, "langkah2": 111.1, "sah": 113.9, "atau": 115.5, "khianat": 115.7, "komen": 117.7}
T = {k: tw(v) for k, v in B.items()}
END_VO = words[-1]["e"]
T["end_vo"] = END_VO
DUR = round(END_VO + 3.0, 2)

js = "// generated by tools/build_story.py — do not edit by hand\n"
js += f"export const DURATION = {DUR};\nexport const VO_LEN = {d.get('duration', END_VO) if isinstance(d, dict) else END_VO};\n"
js += "export const T = " + json.dumps(T) + ";\n"
js += "export const CAPS = " + json.dumps(caps, ensure_ascii=False) + ";\n"
open(os.path.join(ROOT, "assets", "story.js"), "w").write(js)
for c in caps: print(f'{c["a"]:6.2f}-{c["b"]:6.2f}  ' + " ".join(("*" if w["k"] else "") + w["t"] for w in c["w"]))
print("DURATION", DUR)
