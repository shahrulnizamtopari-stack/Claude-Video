#!/usr/bin/env python3
"""Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

FIX = {"diserawak,": "di Sarawak!", "pengurusi": "pengerusi", "timbalan": "Timbalan", "speaker": "Speaker", "serawak": "Sarawak", "Chiang": "Chieng", "Zhen": "Jen",
       "kota": "Kota", "sentosa": "Sentosa", "Tewas": "tewas", "Elislau": "Alice Lau", "batu": "Batu", "lintang.": "Lintang.", "berkurangan": "berkurangan…", "kerusi.": "kerusi!"}
JOIN = {("di", "AP"): "DAP"}
_W = []
for w in W:
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    _W.append(dict(w))
W = _W
# second "pengurusi" is "pengundi" (voters); "undi." after 7 ribu is an exclamation
seen = 0
for k, w in enumerate(W):
    if w["text"] == "pengurusi":
        seen += 1
        if seen == 2: w["text"] = "pengundi"
    if w["text"] == "undi." and k > 2 and W[k - 1]["text"] == "ribu": w["text"] = "undi!"
for k in range(1, len(W)):
    if W[k - 1]["text"] == "diserawak,": W[k]["text"] = W[k]["text"].capitalize()
DROP = set()
DISPLAY = {}
KEY = {"DAP", "tumbang", "di Sarawak!", "pengerusi", "Timbalan", "Speaker", "gagal", "Kota", "Sentosa", "3", "penggal", "875", "Alice Lau", "mengejutkan.", "satu", "lawan",
       "7", "ribu", "undi!", "terkejut.", "menambah", "kerusi!", "tiga", "Batu", "Lintang.", "nama", "besar", "berkurangan…", "prestasi", "calon", "korang?"}
SOFT = set()

words = []
for i, w in enumerate(W):
    t = w["text"]
    if t in DROP:
        words[-1]["e"] = w["end"]; continue
    t = FIX.get(t, t); t = DISPLAY.get(t, t)
    words.append({"t": t, "s": round(w["start"], 3), "e": round(w["end"], 3), "i": i})

def key(w):
    if w["t"] == "calon": return w["s"] > 46
    if w["t"] in ("nama", "besar", "satu"): return w["s"] > 46 if w["t"] != "satu" else 25 < w["s"] < 27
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
WEAK = {"di", "ke", "dan", "yang", "dari", "untuk", "satu", "pada", "kepada", "dengan", "Dalam", "lagi", "pilihan", "Seorang", "seorang", "calon", "nama", "Bawang"}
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
  "tumbang": at("tumbang"), "sarawak": at("di Sarawak!"), "pengerusi": at("pengerusi"), "seorang2": at("Seorang", 2), "timbalan": at("Timbalan"), "dewan": at("Dewan"),
  "dalam": at("Dalam"), "semalam": at("semalam"), "chong": at("Chong"), "gagal": at("gagal"), "merampas": at("merampas"), "kota": at("Kota"), "gps": at("GPS"),
  "sedangkan": at("Sedangkan"), "n3": at("3"), "penggal": at("penggal"), "chong2": at("Chong", 2), "tewas": at("tewas"), "majoriti": at("majoriti"), "n875": at("875"),
  "namun": at("Namun"), "alice": at("Alice Lau"), "mengejutkan": at("mengejutkan"), "pertandingan": at("pertandingan"), "lawan": at("lawan"), "bawang": at("Bawang"),
  "tewas2": at("tewas", 2), "gps2": at("GPS", 2), "majoriti2": at("majoriti", 2), "n7": at("7"), "tapi": at("Tapi"), "terkejut": at("terkejut"), "walaupun": at("Walaupun"),
  "dap3": at("DAP", 3), "menambah": at("menambah"), "daripada2": at("Daripada", 2), "y2021": at("2021"), "tiga": at("tiga"), "selepas": at("selepas"), "batu": at("Batu"),
  "jadi": at("Jadi"), "pengaruh": at("pengaruh"), "berkurangan": at("berkurangan"), "atau": at("atau"), "pengundi": at("pengundi"), "prestasi": at("prestasi"),
  "masing": at("masing-masing"), "apa": at("Apa"), "korang": at("korang"),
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
