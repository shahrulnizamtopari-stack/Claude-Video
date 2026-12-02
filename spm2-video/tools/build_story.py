#!/usr/bin/env python3
"""Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

FIX = {"perperiksaan": "peperiksaan", "boco": "bocor.", "polis,": "polis…", "sejarah,": "Sejarah,", "matematik,": "Matematik,",
       "biologi": "Biologi", "perniagaan.": "Perniagaan.", "Science": "Sains", "fizik": "Fizik", "ditanggung.": "ditangguh.",
       "diperak.": "di Perak.", "penyelir": "penyelia", "metrik": "matrik", "aktar": "Akta", "rahsi": "Rahsia", "rasmi.": "Rasmi.",
       "stadi": "study", "legeh.": "lega.", "hianati": "khianati", "amana.": "amanah.", "pendidikan": "Pendidikan", "Fadlina": "Fadhlina",
       "penghianatan": "pengkhianatan", "Pepereksaan": "Peperiksaan", "ini.": "ni.", "Comment": "Komen", "Rehat": "rehat", "kebal": "kebal"}
NTH = {("Bawa", 1): "Bawah", ("semula.", 2): "semula:", ("ini", 1): "ini"}
_seen = {}
for w in W:
    k = w["text"]; _seen[k] = _seen.get(k, 0) + 1
    if (k, _seen[k]) in NTH: w["text"] = NTH[(k, _seen[k])]
JOIN = {("di", "koyak,"): "dikoyak,"}
_W = []
for w in W:
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    _W.append(dict(w))
W = _W
DROP = set()
DISPLAY = {}
KEY = {"400", "bocor.", "3", "guru.", "Sejarah,", "Matematik,", "Biologi", "Perniagaan.", "ditangguh.", "terlepas?", "Perak.",
       "seorang", "SOP.", "dikoyak,", "telefon.", "matrik", "47", "59", "Direman", "SPM.", "Rahsia", "Rasmi.", "berbulan-bulan.",
       "ulang", "amanah.", "pengkhianatan", "dilindungi.", "11", "21", "salah", "berulang?", "Komen"}
SOFT = {"China"}  # only key inside specific beats (handled below by index)

words = []
for i, w in enumerate(W):
    t = w["text"]
    if t in DROP:
        words[-1]["e"] = w["end"]; continue
    t = FIX.get(t, t); t = DISPLAY.get(t, t)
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
    if re.search(r"[.…?]$", w["t"]) or (w["t"].endswith(",") and len(" ".join(x["t"] for x in cur)) > 12): flush()
flush()
# never end a group on a weak word
WEAK = {"Shah", "Istana", "Menteri", "Pulau", "di", "ke", "dan", "yang", "dari", "untuk", "satu", "ada", "tak", "kod", "supaya", "salah"}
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
        if w["t"].lower().strip(".,?") == text.lower().strip(".,?"):
            c += 1
            if c == n: return w["s"]
    raise SystemExit(f"word not found: {text} #{n}")

def near(x):
    return min(words, key=lambda w: abs(w["s"] - x))["s"]
_TT = dict(lebih=0.03, n400=0.40, bocor1=4.89, ditahan=5.70, n3=6.94, guru=7.50, subjek=7.83, sejarah=9.20, matematik=10.0,
  biologi=10.93, perniagaan=11.77, sains=12.71, fizik=13.31, ditangguh=13.87, tapi=14.59, kebal1=17.17, terlepas=17.83,
  siasatan=18.67, sebuah=20.79, perak=22.00, cctv=22.63, penyelia=23.88, langgar=25.80, bawah=26.67, dikoyak=27.56,
  ditampal=28.67, kertas_g=29.99, gambar=31.29, telefon=31.99, yang_bongkar=32.79, kod=33.87, tular=35.25, bawa2=35.83,
  polis2=37.71, n3b=38.65, berumur=39.91, direman=42.99, soalan_d=44.59, siasatan2=48.23, akta=49.42, bayangkan=50.67,
  study=52.27, dah_jawab=53.55, lega=54.61, sekarang=55.35, sebab2=56.87, khianati=57.81, menteri=59.11, fadhlina=60.21,
  maaf=61.32, pengkhianatan=63.08, tiada=66.59, dilindungi=67.68, peperiksaan2=68.67, n11=70.03, kertas_lain=72.51,
  untuk=74.55, rehat=75.63, kau=77.87, salah=78.26, pada=79.67, berulang=82.83, komen=83.55)
T = {k: near(v) for k, v in _TT.items()}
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
