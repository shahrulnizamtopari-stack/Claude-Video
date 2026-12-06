#!/usr/bin/env python3
"""Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

FIX = {"selat": "Selat", "sunda": "Sunda", "lombok.": "Lombok.", "undang": "undang-undang", "klang": "Klang", "tanjong": "Tanjung", "pelepas,": "Pelepas,",
       "Coba": "Cuba", "kesempatan.": "kesempatan?", "atau": "atau", "102,000": "102,000"}
JOIN = {("antara", "bangsa,"): "antarabangsa,", ("pelabuhan", "klang"): "Pelabuhan Klang"}
_W = []
for w in W:
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    _W.append(dict(w))
W = _W
DROP = set()
DISPLAY = {}
# 1 = red (cost / controversy), 2 = blue (ECRL / neutral fact), 3 = yellow (key idea)
# 1 = red (closure / danger / cost), 2 = blue (Malaysia-Indonesia / fact), 3 = yellow (key idea)
KEY = {"tutup": 1, "Melaka?": 2, "Tujuh": 3, "hari": 3, "urat": 3, "nadi": 3, "102,000": 3, "300": 3, "satu": 3, "pertiga": 3, "separuh": 1, "China.": 1,
       "ditutup,": 1, "Sunda": 3, "Lombok.": 3, "Indonesia.": 2, "melambung,": 1, "mendadak": 1, "naik": 1, "harga.": 1, "senjata": 3, "transit.": 2,
       "digantung.": 1, "tutup,": 1, "perang": 1, "Pelabuhan Klang": 2, "Tanjung": 2, "Pelepas,": 2, "rugi": 1, "berbilion": 1, "rahsia": 3, "gerun": 1, "percuma": 2, "komen.": 3}
SOFT = {"China"}  # only key inside specific beats (handled below by index)

words = []
for i, w in enumerate(W):
    t = w["text"]
    if t in DROP:
        words[-1]["e"] = w["end"]; continue
    t = FIX.get(t, t); t = DISPLAY.get(t, t)
    words.append({"t": t, "s": round(w["start"], 3), "e": round(w["end"], 3), "i": i})

def key(w):
    return KEY.get(w["t"], 0)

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
WEAK = {"Tahun", "Lim", "Guan", "Kos", "kos", "binaan", "Hari", "Tambang", "Unjuran", "hasil", "Perdana", "bank", "Laluan", "kawasan", "bekas", "pembantu", "masa", "Siapa", "paling", "Jadi", "atau", "Tapi", "sebelum", "lebih", "kereta", "Nombor", "Kat", "cuma", "Tahun", "Dah", "bila", "syarikat", "hampir", "Proton", "milik", "Ini", "Alat", "Nilai", "korang", "kat", "atas", "lebih", "Kalau", "Istana", "Menteri", "Pulau", "di", "ke", "dan", "yang", "dari", "untuk", "satu", "ada", "tak", "kod", "supaya", "salah"}
for k in range(len(groups) - 1):
    while groups[k] and groups[k][-1]["t"] in WEAK and len(groups[k]) > 1:
        groups[k + 1].insert(0, groups[k].pop())

# merge tiny groups (one short word) into the previous group when it still fits
k = 1
while k < len(groups):
    txt = lambda g: " ".join(x["t"] for x in g)
    if (len(groups[k]) == 1 or len(txt(groups[k])) <= 8) and not groups[k - 1][-1]["t"].endswith("!") and len(txt(groups[k - 1] + groups[k])) <= 30:
        groups[k - 1] += groups.pop(k)
    else:
        k += 1

caps = []
for k, g in enumerate(groups):
    a = g[0]["s"] - 0.08
    b = groups[k + 1][0]["s"] - 0.08 if k + 1 < len(groups) else g[-1]["e"] + 1.2
    caps.append({"a": round(a, 3), "b": round(b, 3), "w": [{"t": w["t"].replace(",", "").replace(".", "") if False else w["t"],
                 "at": w["s"], "k": key(w)} for w in g]})

def at(text, n=1):
    c = 0
    for w in words:
        if w["t"].lower().strip(".,?:…!\u201c\u201d") == text.lower().strip(".,?:…!\u201c\u201d"):
            c += 1
            if c == n: return w["s"]
    raise SystemExit(f"word not found: {text} #{n}")

T = {
  "malaysia1": at("Malaysia"), "tutup": at("tutup"), "melaka1": at("Melaka"), "tujuh": at("Tujuh"), "ramai": at("Ramai"), "urat": at("urat"), "tahun": at("Tahun"),
  "n102": at("102,000"), "n300": at("300"), "hampir2": at("Hampir", 2), "pertiga": at("pertiga"), "laut": at("laut"), "termasuk": at("Termasuk"), "separuh": at("separuh"),
  "china": at("China"), "kalau2": at("Kalau", 2), "pusing": at("pusing"), "sunda": at("Sunda"), "lombok": at("Lombok"), "milik": at("milik"), "tambang": at("Tambang"),
  "insurans": at("insurans"), "harga": at("harga"), "mendadak": at("mendadak"), "barang": at("barang"), "tapi": at("Tapi"), "kuasa": at("kuasa"), "senjata": at("senjata"),
  "sebab": at("Sebab"), "undang": at("undang-undang"), "transit": at("transit"), "digantung": at("digantung"), "kalau4": at("Kalau", 4), "perang": at("perang"),
  "pelabuhan": at("pelabuhan"), "klang": at("Pelabuhan Klang"), "rugi": at("rugi"), "jadi": at("Jadi", 2), "rahsia": at("rahsia"), "gerun": at("gerun"), "atau2": at("atau", 2),
  "percuma": at("percuma"), "cuba": at("Cuba"), "naik2": at("naik", 2), "senjata2": at("senjata", 2),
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
