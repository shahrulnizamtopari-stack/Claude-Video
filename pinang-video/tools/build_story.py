#!/usr/bin/env python3
"""(pinang-video) Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = [dict(w) for w in (d if isinstance(d, list) else d["words"])]

# pair joins: "di tanda tangan ni." -> "ditandatangani:"
JOIN = {("di", "tanda"): "ditanda", ("ditanda", "tangan"): "ditandatangan", ("ditandatangan", "ni."): "ditandatangani:"}
_W = []
for w in W:
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    _W.append(w)
W = _W
FIX = {"perseketuan": "Persekutuan", "perseketuan,": "Persekutuan,", "kedah": "Kedah", "kedah.": "Kedah.", "kedah,": "Kedah,", "Sebabnya,": "Sebabnya?",
       "syarikat": "Syarikat", "India": "Hindia", "Inggris": "Inggeris", "itu": "tu", "itu.": "tu.", "siam.": "Siam.", "$6,000": "6,000 dolar", "spanyol": "Sepanyol",
       "seberang": "Seberang", "pry": "Perai", "pulak": "pula", "$10,000.": "10,000.", "$10,000": "10,000", "$10": "10", "$100": "100", "$300": "300",
       "kabinet": "Kabinet", "pineng,": "Penang,", "perlembagaan,": "Perlembagaan,", "jawab.": "jawab:", "lagi.": "lagi:", "dinaikkan.": "dinaikkan…", "merdeka": "merdeka,", "Ikut": "ikut",
       "sendiri.": "sendiri,", "Bukan": "bukan"}
words = []
for i, w in enumerate(W):
    t = FIX.get(w["text"], w["text"])
    words.append({"t": t, "s": round(w["start"], 3), "e": round(w["end"], 3)})
for k in range(len(words) - 1):  # "pulau pinang" -> "Pulau Pinang"
    if words[k]["t"].lower() == "pulau" and words[k + 1]["t"].lower().startswith("pinang"):
        words[k]["t"] = "Pulau"; words[k + 1]["t"] = "P" + words[k + 1]["t"][1:]

KEY = {"10", "juta", "240", "1786,", "Francis", "Light", "Siam.", "pernah", "datang.", "1791,", "Gagal.", "6,000 dolar", "Sepanyol", "10,000.", "berhenti.", "10,000",
       "60", "2018,", "bukan", "semua.", "cukup.", "100", "300", "mahkamah.", "sendiri,", "sewa.", "dinaikkan…", "dihentikan", "komen"}
key = lambda w: w["t"] in KEY

groups, cur = [], []
def flush():
    global cur
    if cur: groups.append(cur); cur = []
for w in words:
    if cur and len(" ".join(x["t"] for x in cur + [w])) > 26: flush()
    cur.append(w)
    if re.search(r"[.…?!:]$", w["t"]) or (w["t"].endswith(",") and len(" ".join(x["t"] for x in cur)) > 12): flush()
flush()
WEAK = {"Menteri", "Pulau", "di", "ke", "dan", "Dan", "yang", "dari", "satu", "tak", "dengan", "bayar", "Sultan", "jadi"}
for k in range(len(groups) - 1):
    while groups[k] and groups[k][-1]["t"] in WEAK and len(groups[k]) > 1:
        groups[k + 1].insert(0, groups[k].pop())
k = 1
txt = lambda g: " ".join(x["t"] for x in g)
while k < len(groups):
    if (len(groups[k]) == 1 or len(txt(groups[k])) <= 8) and len(txt(groups[k - 1] + groups[k])) <= 30: groups[k - 1] += groups.pop(k)
    else: k += 1
caps = []
for k, g in enumerate(groups):
    a = g[0]["s"] - 0.08
    b = groups[k + 1][0]["s"] - 0.08 if k + 1 < len(groups) else g[-1]["e"] + 1.2
    caps.append({"a": round(a, 3), "b": round(b, 3), "w": [{"t": w["t"], "at": w["s"], "k": 1 if key(w) else 0} for w in g]})

norm = lambda s: s.lower().strip(".,?:…!")
def at(text, n=1, after=0):
    c = 0
    for w in words:
        if w["s"] >= after and norm(w["t"]) == norm(text):
            c += 1
            if c == n: return w["s"]
    raise SystemExit(f"word not found: {text} #{n}")

T = {"juta1": at("juta"), "persekutuan1": at("Persekutuan"), "kedah1": at("Kedah"), "sebabnya": at("Sebabnya"), "satu1": at("satu"), "pulau1": at("pulau"), "n240": at("240"),
     "y1786": at("1786"), "francis": at("Francis"), "syarikat": at("Syarikat"), "mendarat": at("mendarat"), "sultan1": at("Sultan"), "serahkan": at("serahkan"), "harapan": at("harapan"),
     "british1": at("British"), "siam": at("Siam"), "tapi1": at("Tapi"), "pernah": at("pernah"), "datang": at("datang"), "y1791": at("1791"), "sultan2": at("Sultan", 2), "ambil": at("ambil"),
     "gagal": at("Gagal"), "lepas": at("Lepas"), "perjanjian": at("perjanjian"), "british2": at("British", 2), "d6000": at("6,000 dolar"), "setahun1": at("setahun"), "y1800": at("1800"),
     "seberang": at("Seberang"), "naik1": at("naik"), "d10000": at("10,000"), "malaysia": at("Malaysia"), "merdeka": at("merdeka"), "berhenti": at("berhenti"),
     "perlembagaan1": at("Perlembagaan"), "cuma": at("Cuma"), "r10000": at("10,000", 2), "selama": at("selama"), "n60": at("60"), "y2018": at("2018"), "kabinet": at("Kabinet"),
     "naikkan": at("naikkan"), "juta10": at("juta", 2), "setahun2": at("setahun", 2), "dan_yang": at("Dan", 1, at("setahun", 2)), "bukan1": at("bukan"), "duit2": at("Duit", 2), "kita": at("kita"),
     "semua": at("semua"), "tapi_kedah": at("Tapi", 1, at("semua")), "cukup": at("cukup"), "y2021": at("2021"), "menteri": at("Menteri"), "n100": at("100"), "tahun_ni": at("Tahun", 1, at("100")),
     "n300": at("300"), "setahun3": at("setahun", 3), "dan_kedah": at("Dan", 1, at("300")), "sedia": at("sedia"), "mahkamah1": at("mahkamah"), "pg_jawab": at("Pulau", 1, at("mahkamah")),
     "ikut": at("ikut"), "negeri": at("negeri"), "bukan2": at("bukan", 2), "sewa": at("sewa"), "jumpa": at("Jumpa"), "mahkamah2": at("mahkamah", 2), "jadi": at("Jadi", 1, at("mahkamah", 2)),
     "dinaikkan": at("dinaikkan"), "atau": at("Atau"), "dihentikan": at("dihentikan"), "orang1": at("Orang"), "penang": at("Penang"), "komen": at("komen")}
END_VO = words[-1]["e"]; T["end_vo"] = END_VO
DUR = round(END_VO + 3.0, 2)
js = "// generated by tools/build_story.py — do not edit by hand\n"
js += f"export const DURATION = {DUR};\nexport const VO_LEN = {d.get('duration', END_VO) if isinstance(d, dict) else END_VO};\n"
js += "export const T = " + json.dumps(T) + ";\nexport const CAPS = " + json.dumps(caps, ensure_ascii=False) + ";\n"
open(os.path.join(ROOT, "assets", "story.js"), "w").write(js)
for c in caps: print(f'{c["a"]:6.2f}-{c["b"]:6.2f}  ' + " ".join(("*" if w["k"] else "") + w["t"] for w in c["w"]))
print("DURATION", DUR); print(json.dumps(T))
