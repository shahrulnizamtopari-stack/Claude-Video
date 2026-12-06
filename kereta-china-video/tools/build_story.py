#!/usr/bin/env python3
"""Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

FIX = {"Cherry,": "Chery,", "Jakku,": "Jaecoo,", "Gili,": "Geely,", "gili.": "Geely.", "EMS,": "e.MAS,", "QVE,": "QV-E,", "screen": "skrin",
       "Service": "Servis", "warenti": "waranti", "Muflis,": "muflis,", "budget": "bajet", "Bukitkan": "Buktikan", "1600": "1,600", "Honda.": "Honda!",
       "rakyat": "rakyat\u2026", "twist.": "twist\u2026", "selamat.": "\u201cselamat\u201d?", "poket": "poket\u2026", "jangka.": "jangka?", "pula.": "pula?", "Jepun.": "Jepun?",
       "goyah,": "goyah.", "dulu,": "dulu."}
JOIN = {("peru", "dua"): "Perodua"}
_W = []
for w in W:
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    _W.append(dict(w))
W = _W
DROP = set()
DISPLAY = {}
# 1 = red (China), 2 = blue (Japan / local), 3 = yellow (key idea)
KEY = {"jari.": 3, "2018,": 3, "1,600": 3, "50": 1, "ribu.": 1, "Honda!": 2, "baik": 3, "perangkap": 1, "bunuh": 1, "Jepun?": 2, "100": 3, "spesifikasi": 2, "asas.": 2,
       "BYD,": 1, "Chery,": 1, "Jaecoo,": 1, "Geely,": 1, "skrin": 3, "mewah,": 3, "keselamatan": 3, "penuh.": 3, "murah?": 3, "kapasiti,": 1, "perang": 1, "teruk,": 1, "dibanjirkan": 1,
       "Thailand,": 3, "satu": 1, "pertiga": 1, "goyah.": 2, "pecut.": 3, "e.MAS,": 2, "Perodua": 2, "QV-E,": 2, "plot": 3, "twist\u2026": 3, "separuh": 1, "Geely.": 1,
       "bom": 1, "jangka": 1, "jatuh": 1, "cepat.": 1, "Neta": 1, "muflis,": 1, "terkapai-kapai.": 1, "tutup,": 1, "hilang.": 1, "penyelamat": 3, "poket\u2026": 3, "jangka?": 1,
       "canggih": 1, "\u201cselamat\u201d?": 2, "komen.": 3}
SOFT = {"China"}  # only key inside specific beats (handled below by index)

words = []
for i, w in enumerate(W):
    t = w["text"]
    if t in DROP:
        words[-1]["e"] = w["end"]; continue
    t = FIX.get(t, t); t = DISPLAY.get(t, t)
    words.append({"t": t, "s": round(w["start"], 3), "e": round(w["end"], 3), "i": i})

for w in words:
    if w["t"] == "ni,": w["t"] = "ni?"; break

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
WEAK = {"100", "skrin", "dengan", "dalam", "8", "jadi", "atau", "dah", "Kos", "lebih", "kereta", "Nombor", "Kat", "cuma", "Tahun", "Dah", "bila", "syarikat", "hampir", "Proton", "milik", "Ini", "Alat", "Nilai", "korang", "kat", "atas", "lebih", "Kalau", "Istana", "Menteri", "Pulau", "di", "ke", "dan", "yang", "dari", "untuk", "satu", "ada", "tak", "kod", "supaya", "salah"}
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
  "dulu": at("Dulu"), "jari": at("jari"), "y2018": at("2018"), "n1600": at("1,600"), "lapan": at("8"), "tahunni": at("Tahun", 2), "n50": at("50"), "dah": at("Dah"), "honda": at("Honda"),
  "berita": at("berita"), "atau1": at("atau"), "perangkap": at("perangkap"), "bunuh": at("bunuh"), "jepun1": at("Jepun"), "jujur": at("Jujur"), "dulu2": at("dulu", 2), "n100a": at("100"),
  "spek": at("spesifikasi"), "sekarang": at("Sekarang"), "byd": at("BYD"), "chery": at("Chery"), "jaecoo": at("Jaecoo"), "geely1": at("Geely"), "harga1": at("harga"), "n100b": at("100", 2),
  "skrin": at("skrin"), "mewah": at("mewah"), "ciri": at("ciri"), "tapi1": at("Tapi"), "kenapa": at("kenapa"), "murah": at("murah"), "katchina": at("Kat", 2), "kilang": at("kilang"),
  "kapasiti": at("kapasiti"), "perang": at("perang"), "teruk": at("teruk"), "banjir": at("dibanjirkan"), "negara": at("negara"), "thai1": at("Thailand"), "sapu": at("sapu"),
  "pertiga": at("pertiga"), "jepun3": at("Jepun", 3), "goyah": at("goyah"), "malaysia2": at("Malaysia", 2), "pecut": at("pecut"), "proton1": at("Proton"), "emas": at("e.MAS"),
  "perodua": at("Perodua"), "qve": at("QV-E"), "plot": at("plot"), "proton2": at("Proton", 2), "separuh": at("separuh"), "geely2": at("Geely", 2), "tapi2": at("Tapi", 2),
  "bom1": at("bom"), "nilai": at("Nilai"), "jatuh": at("jatuh"), "alat": at("Alat"), "thai2": at("Thailand", 2), "neta": at("Neta"), "muflis": at("muflis"), "ribuan": at("ribuan"),
  "servis": at("Servis"), "waranti": at("waranti"), "jadi1": at("jadi"), "jadi2": at("Jadi", 2), "penyelamat": at("penyelamat"), "bom2": at("bom", 2), "kalau": at("Kalau"), "n100c": at("100", 3),
  "berani": at("berani"), "canggih": at("canggih"), "setia": at("setia"), "selamat": at("\u201cselamat\u201d"), "buktikan": at("Buktikan"),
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
