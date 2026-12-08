#!/usr/bin/env python3
"""Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

FIX = {"menit": "minit", "Api": "api", "Laju.": "laju.", "Laju": "laju", "Baru.": "Bharu.", "Baru,": "Bharu,", "2": "Dua", "2-2": "Dua-dua",
       "break.": "brek.", "ditanggung.": "ditangguh.", "Comment!": "Komen!", "160.": "160 km/j."}
JOIN = {}
_W = []
for w in W:
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    _W.append(dict(w))
W = _W
DROP = set()
DISPLAY = {}
# 1 = red (HSR / dead / loss), 2 = blue (ECRL / goes ahead), 3 = yellow (number / key idea)
KEY = {"laju.": 3, "90": 3, "ECRL": 2, "Bharu.": 2, "Bharu,": 2, "mega.": 3, "2016.": 3, "HSR": 1, "HSR,": 1, "HSR.": 1, "350": 3, "300": 3, "110": 3, "665": 3, "160 km/j.": 3,
       "4": 3, "75": 3, "2018,": 3, "bertukar.": 1, "brek.": 1, "diteruskan.": 2, "ditangguh.": 1, "2020,": 3, "mati.": 1, "102": 3, "320": 3, "dibina.": 1, "swasta": 2,
       "Tujuh": 3, "keputusan.": 1, "Pantai": 2, "Timur": 2, "peluru": 1, "Komen!": 3}
SOFSOFT = set()

words = []
for i, w in enumerate(W):
    t = w["text"]
    if t in DROP:
        words[-1]["e"] = w["end"]; continue
    t = FIX.get(t, t); t = DISPLAY.get(t, t)
    words.append({"t": t, "s": round(w["start"], 3), "e": round(w["end"], 3), "i": i})

# per-occurrence tweaks: last "je." is a question; "satu" only in "nombor satu"; "orang luar je?" at the end is red
for w in words:
    pass
def key(w):
    if "kk" in w: return max(w["kk"], 0)
    return KEY.get(w["t"], 0)

# group: split at sentence ends, then commas, max ~24 chars per group
groups, cur = [], []
def flush():
    global cur
    if cur: groups.append(cur); cur = []
for w in words:
    cand = " ".join(x["t"] for x in cur + [w])
    if cur and (len(cand) > 26 or False): flush()
    cur.append(w)
    if re.search(r"[.…?!”]$", w["t"]) or (w["t"].endswith(",") and len(" ".join(x["t"] for x in cur)) > 12): flush()
flush()
# never end a group on a weak word
WEAK = {"Tahun", "Lim", "Guan", "Kos", "kos", "binaan", "Hari", "Tambang", "Unjuran", "hasil", "Perdana", "bank", "Laluan", "kawasan", "bekas", "pembantu", "masa", "Siapa", "paling", "Jadi", "atau", "Tapi", "sebelum", "lebih", "kereta", "Nombor", "Kat", "cuma", "Tahun", "Dah", "bila", "syarikat", "hampir", "Proton", "milik", "Ini", "Alat", "Nilai", "kat", "atas", "lebih", "Kalau", "Istana", "Menteri", "Pulau", "di", "ke", "dan", "yang", "dari", "untuk", "satu", "ada", "tak", "kod", "supaya", "salah"}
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
  "bulan": at("Bulan"), "naik": at("naik"), "laju1": at("laju"), "kl": at("KL"), "n90": at("90"), "tapi1": at("Tapi"), "buka": at("buka"), "ecrl1": at("ECRL"), "kota1": at("Kota"),
  "dua": at("Dua"), "mega": at("mega"), "duadua1": at("Dua-dua"), "n2016": at("2016"),
  "hsr1": at("HSR"), "n350": at("350"), "laju2": at("laju", 2), "n300": at("300"), "kos1": at("Kos"), "n110": at("110"),
  "ecrl2": at("ECRL", 2), "n665": at("665"), "laju3": at("laju", 3), "n160": at("160 km/j"), "gombak": at("Gombak"), "n4": at("4"), "kos2": at("Kos", 2), "n75": at("75"),
  "n2018": at("2018"), "bertukar": at("bertukar"), "duadua2": at("Dua-dua", 2), "brek": at("brek"), "ecrl3": at("ECRL", 3), "dirunding": at("dirunding"), "diteruskan": at("diteruskan"),
  "hsr2": at("HSR", 2), "ditangguh": at("ditangguh"), "lepas": at("Lepas"), "n2020": at("2020"), "terus": at("terus"), "mati": at("mati"),
  "malaysia": at("Malaysia"), "bayar": at("bayar"), "n102": at("102"), "dolar": at("dolar"), "lebih": at("Lebih"), "n320": at("320"), "untuk": at("untuk"), "pernah": at("pernah"), "dibina": at("dibina"),
  "sekarang": at("Sekarang"), "hidupkan": at("hidupkan"), "tapi2": at("Tapi", 2), "syarat": at("syarat"), "swasta": at("swasta"), "bukan": at("bukan"), "tujuh": at("Tujuh"), "hantar": at("hantar"),
  "sampai2": at("Sampai", 2), "keputusan": at("keputusan"), "jadi": at("Jadi"), "pantai": at("Pantai"), "atau": at("atau"), "peluru": at("peluru"), "sg4": at("Singapura", 4),
  "kalau": at("Kalau"), "satu": at("satu"), "korang": at("korang"), "mana": at("mana"), "komen": at("Komen"),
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
