#!/usr/bin/env python3
"""Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

FIX = {"ini": "ni", "perlis": "Perlis", "negeri-negri.": "negeri-negeri.", "1334": "1,334", "didawa": "didakwa", "didawa.": "didakwa.", "terovong": "terowong",
       "istrinya": "isterinya", "tambat": "tambak", "SPR,": "SPRM,", "May": "Mei", "disabedkan": "disabitkan", "scandal": "skandal", "lesson": "lesen",
       "mineral,": "mineral?", "adun": "ADUN", "utara,": "utara.", "menteri": "Menteri", "besar": "Besar", "ketua": "Ketua", "jabatan": "Jabatan", "air.": "Air."}
JOIN = {("setiap", "usaha"): "setiausaha"}
SPLITW = {"belediri.": ["bela", "diri."], "pinang-pula,": ["Pinang", "pula,"]}
_W = []
for w in W:
    t = FIX.get(w["text"], w["text"])
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    if t in SPLITW:
        parts = SPLITW[t]; n = sum(len(x) for x in parts); s0 = w["start"]; d = w["end"] - w["start"]
        for x in parts:
            e = s0 + d * len(x) / n; _W.append({**w, "text": x, "start": s0, "end": e}); s0 = e
        continue
    _W.append({**w, "text": t})
W = _W
for k in range(1, len(W)):
    if re.search(r"[.?!]$", W[k - 1]["text"]) and W[k]["text"][:1].islower(): W[k] = {**W[k], "text": W[k]["text"][:1].upper() + W[k]["text"][1:]}
DROP = set()
DISPLAY = {}
KEY = {"Rasuah", "KL", "berjuta", "2024", "ramai", "palsu", "percutian", "bela", "terowong", "suapan", "saksi,", "tak", "bersalah.", "ditahan,", "1,334", "5", "38",
       "tambak", "79", "separuh", "awam.", "gempak,", "rampas", "disabitkan", "serentak,", "8", "114", "96", "je.", "lesen", "2", "kenapa", "je?", "kuasa,", "cadangan", "banteras", "komen."}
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
  "rasuah": at("Rasuah"), "kl": at("KL"), "perlis1": at("Perlis"), "sabah1": at("Sabah"), "berjuta": at("berjuta"), "negeri": at("negeri-negeri"),
  "tahun24": at("Tahun"), "sprm1": at("SPRM"), "tahan": at("tahan"), "n1334": at("1,334"), "ramai": at("ramai"), "sejak": at("sejak"),
  "mula": at("Mula"), "utara": at("utara"), "perlis2": at("Perlis", 2), "tuntutan": at("tuntutan"), "palsu": at("palsu"), "percutian": at("percutian"),
  "januari": at("Januari"), "bela": at("bela"),
  "pinang": at("Pinang"), "terowong": at("terowong"), "ketua": at("Ketua"), "suapan": at("suapan"), "lima": at("5"), "saksi": at("saksi"), "mengaku": at("mengaku"),
  "melaka": at("Melaka"), "februari": at("Februari"), "setiausaha": at("setiausaha"), "ditahan1": at("ditahan"), "disyaki": at("disyaki"), "tambak": at("tambak"),
  "johor": at("Johor"), "tujuh": at("79"), "ditahan2": at("ditahan", 2), "separuh": at("separuh"),
  "tapi1": at("Tapi"), "gempak": at("gempak"), "sabah2": at("Sabah", 2), "y2016": at("2016"), "rampas": at("rampas"), "jabatan": at("Jabatan"),
  "mei": at("Mei"), "disabitkan": at("disabitkan"), "hukuman1": at("Hukuman"), "serentak": at("serentak"), "lapan2": at("8"),
  "skandal": at("skandal"), "lesen": at("lesen"), "dua": at("2"), "adun": at("ADUN"), "kenapa": at("kenapa"),
  "jadi": at("Jadi", 2), "kuasa": at("kuasa"), "cadangan": at("cadangan"), "banteras": at("banteras"), "malaysia": at("Malaysia"), "komen": at("komen"),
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
