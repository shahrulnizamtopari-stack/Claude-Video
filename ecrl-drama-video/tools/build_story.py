#!/usr/bin/env python3
"""Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

FIX = {"bersalahkan,": "dipersalahkan,", "dipersalahkan?": "dipersalahkan,", "CRL": "ECRL", "Dizember": "Disember", "tahu,": "tahu\u2026", "Guaneng": "Guan Eng", "Mahadir": "Mahathir",
       "keselatan.": "ke selatan.", "panas,": "panas\u2026", "mendawa,": "mendakwa", "dawaan": "dakwaan", "Wujuran": "Unjuran", "pertama,": "pertama?", "aja.": "je.",
       "depan": "depan\u2026", "warisi.": "warisi?", "ringgit,": "ringgit.", "Atau": "atau", "sekitar": "Sekitar"}
JOIN = {("Kota", "Baru,"): "Kota Bharu,", ("Kota", "Bharu,"): "Kota Bharu,", ("kota", "baru,"): "Kota Bharu,", ("tanda", "tangan"): "tandatangan", ("di", "biayai"): "dibiayai",
        ("di", "alih"): "dialih", ("satu", "MDB."): "1MDB.", ("Tambang", "gombak"): "Tambang Gombak"}
_W = []
for w in W:
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    _W.append(dict(w))
W = _W
DROP = set()
DISPLAY = {}
# 1 = red (cost / controversy), 2 = blue (ECRL / neutral fact), 3 = yellow (key idea)
KEY = {"12": 2, "drama": 1, "politik.": 1, "idea?": 3, "2016,": 3, "Najib": 3, "CCCC.": 1, "55": 1, "bilion": 1, "85%": 1, "pinjaman": 1, "China.": 1, "2018,": 3, "bertukar.": 3,
       "81": 1, "digantung.": 1, "Mahathir": 3, "44": 2, "ke selatan.": 2, "2020,": 3, "lagi.": 3, "utara,": 2, "50": 1, "Selangor": 3, "bantah,": 1, "tadahan": 2, "terancam.": 1,
       "panas\u2026": 1, "mahkamah,": 3, "mendakwa": 3, "1MDB.": 1, "nafikan,": 2, "dibuktikan.": 2, "75": 1, "125": 3, "190": 2, "juta": 2, "Empat": 3, "kerajaan,": 3, "satu": 3, "landasan.": 3,
       "pelaburan": 2, "depan\u2026": 2, "beban": 1, "warisi?": 1, "dipersalahkan,": 1, "dipuji?": 2, "komen.": 3}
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
  "ecrl1": at("ECRL"), "n12": at("12"), "tapi1": at("Tapi"), "drama": at("drama"), "siapa": at("Siapa"), "y2016": at("2016"), "najib1": at("Najib"), "cccc": at("CCCC"),
  "harga": at("Harga"), "n55": at("55"), "n85": at("85%"), "pinjaman": at("pinjaman"), "y2018": at("2018"), "bertukar1": at("bertukar"), "lim": at("Lim"), "n81": at("81"),
  "gantung": at("digantung"), "mahathir": at("Mahathir"), "runding": at("runding"), "n44": at("44"), "selatan": at("ke selatan"), "tapi2": at("Tapi", 2), "y2020": at("2020"),
  "bertukar2": at("bertukar", 2), "utara": at("utara"), "n50": at("50"), "selangor": at("Selangor"), "tadahan": at("tadahan"), "bab": at("bab"), "mahkamah": at("mahkamah"),
  "dakwa": at("mendakwa"), "mdb": at("1MDB"), "najib3": at("Najib", 3), "nafikan": at("nafikan"), "dibuktikan": at("dibuktikan"), "hari": at("Hari"), "n75": at("75"),
  "tambang": at("Tambang Gombak"), "n125": at("125"), "unjuran": at("Unjuran"), "n190": at("190"), "lima": at("Empat"), "landasan": at("landasan"), "jadi": at("Jadi"),
  "pelaburan": at("pelaburan"), "beban": at("beban"), "siapa2": at("Siapa", 2), "tulis": at("Tulis"),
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
