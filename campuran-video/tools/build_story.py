#!/usr/bin/env python3
"""Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

FIX = {"amno": "UMNO", "barisan": "Barisan", "nasional": "Nasional", "Kerjaan": "Kerajaan", "merdeka,": "Merdeka,", "langkah,": "Langkah", "Parliament": "Parlimen",
       "pas": "PAS", "bersatu": "Bersatu", "kongsikkuasa,": "kongsi kuasa,", "sekutum": "sekutu", "rajo.": "merajuk.", "Coba": "Cuba", "bergerak.": "bergerak?",
       "sekarang.": "sekarang?", "kali,": "kali,", "pulak": "pula", "tamat.": "tamat.", "satu,": "satu"}
JOIN = {("PRU", "14"): "PRU14", ("PRU", "15"): "PRU15"}
_W = []
for w in W:
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    _W.append(dict(w))
W = _W
DROP = set()
DISPLAY = {}
KEY = {"tamat.", "matang", "lambat", "61", "UMNO", "Barisan", "Nasional", "stabil,", "lemah.", "PRU14", "2018", "tumbang.", "Sheraton", "3", "Perdana", "Menteri",
       "PRU15", "tergantung.", "112", "kerusi.", "PH", "BN", "GPS", "GRS", "PAS", "Bersatu", "PN.", "semak", "imbang.", "main", "selamat", "merajuk.", "kuat", "campuran", "komen."}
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
    if re.search(r"[.…?!”]$", w["t"]) or (w["t"].endswith(",") and len(" ".join(x["t"] for x in cur)) > 12): flush()
flush()
# never end a group on a weak word
WEAK = {"Kalau", "Istana", "Menteri", "Pulau", "di", "ke", "dan", "yang", "dari", "untuk", "satu", "ada", "tak", "kod", "supaya", "salah"}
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

T = {
  "tamat": at("tamat"), "demokrasi": at("demokrasi"), "matang": at("matang"), "lambat": at("lambat"), "ikut": at("Ikut"), "n61": at("61"), "merdeka": at("Merdeka"),
  "umno": at("UMNO"), "barisan": at("Barisan"), "pegang": at("pegang"), "kerajaan": at("Kerajaan"), "stabil": at("stabil"), "dasar": at("dasar"), "lemah": at("lemah"),
  "semuanya": at("Semuanya"), "pru14": at("PRU14"), "y2018": at("2018"), "dominasi": at("dominasi"), "tumbang": at("tumbang"), "dua": at("Dua"), "langkah": at("Langkah"),
  "sheraton": at("Sheraton"), "n3": at("3"), "perdana": at("Perdana"), "menteri": at("Menteri"), "penggal": at("penggal"), "kemuncak": at("Kemuncaknya"), "pru15": at("PRU15"),
  "y2022": at("2022"), "pertama": at("pertama"), "tergantung": at("tergantung"), "tak": at("Tak"), "n112": at("112"), "akhirnya": at("Akhirnya"), "musuh": at("musuh"),
  "ph": at("PH"), "bn": at("BN"), "bergabung": at("bergabung"), "gps": at("GPS"), "grs": at("GRS"), "bentuk": at("bentuk"), "manakala": at("manakala"), "pas": at("PAS"),
  "bersatu": at("Bersatu"), "pembangkang2": at("pembangkang", 2), "pn": at("PN"), "tapi2": at("Tapi", 3), "kongsi": at("kongsi kuasa"), "pihak1": at("pihak"),
  "semak": at("semak"), "imbang": at("imbang"), "pihak2": at("Pihak", 2), "main": at("main"), "selamat": at("selamat"), "takut": at("takut"), "merajuk": at("merajuk"), "korang": at("Korang"),
  "gabungan2": at("gabungan", 2), "campuran": at("campuran"), "cuba": at("Cuba"), "komen": at("komen"),
}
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
