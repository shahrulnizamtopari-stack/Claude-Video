#!/usr/bin/env python3
"""(siam-1909-video) Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = [dict(w) for w in (d if isinstance(d, list) else d["words"])]

JOIN = {("tanda", "tangan,"): "tandatangan,", ("tanda", "tangan"): "tandatangan"}
_W = []
for w in W:
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    _W.append(w)
W = _W
FIX = {"keraja": "ke raja", "siam.": "Siam.", "siam": "Siam", "Maj": "Mac", "ini,": "ni,", "ini": "ni", "golok": "Golok", "golok,": "Golok,",
       "satu.": "Satun.", "logat": "loghat", "sudara": "saudara", "Comment": "Komen", "3": "tiga", "10": "Sepuluh"}
words = [{"t": FIX.get(w["text"], w["text"]), "s": round(w["start"], 3), "e": round(w["end"], 3)} for w in W]
for k in range(len(words) - 1):
    if words[k]["t"] == "sungai" and words[k + 1]["t"].startswith("Golok"): words[k]["t"] = "Sungai"

KEY = {"emas", "Malaysia.", "berubah?", "1909.", "1909,", "persahabatan", "naungan.", "tiga", "Bangkok.", "Perlis", "pertukaran,", "mahkamahnya", "dilukis",
       "Golok", "Golok,", "Satun.", "Patani", "1943,", "Thailand.", "kembali.", "600", "km", "sama,", "berbeza.", "negara.", "Komen", "Mac"}
key = lambda i, w: w["t"] in KEY or (w["t"] == "Siam." and i == next(j for j, x in enumerate(words) if x["t"] == "Siam."))

groups, cur = [], []
def flush():
    global cur
    if cur: groups.append(cur); cur = []
for i, w in enumerate(words):
    w["i"] = i
    if cur and len(" ".join(x["t"] for x in cur + [w])) > 30: flush()
    cur.append(w)
    if re.search(r"[.…?!:]$", w["t"]) or (w["t"].endswith(",") and len(" ".join(x["t"] for x in cur)) > 12): flush()
flush()
WEAK = {"di", "ke", "dan", "Dan", "yang", "dari", "dengan", "kepada", "atau", "tanda", "Tanda", "Sungai", "sungai", "orang", "Tahun", "tahun", "dua", "Sepuluh", "lebih", "Satu", "masih", "pegang", "ke raja"}
for k in range(len(groups) - 1):
    while groups[k] and groups[k][-1]["t"] in WEAK and len(groups[k]) > 1:
        groups[k + 1].insert(0, groups[k].pop())
k = 1
txt = lambda g: " ".join(x["t"] for x in g)
while k < len(groups):
    if (len(groups[k]) == 1 or len(txt(groups[k])) <= 8) and len(txt(groups[k - 1] + groups[k])) <= 34: groups[k - 1] += groups.pop(k)
    else: k += 1
caps = []
for k, g in enumerate(groups):
    a = g[0]["s"] - 0.08
    b = groups[k + 1][0]["s"] - 0.08 if k + 1 < len(groups) else g[-1]["e"] + 1.2
    caps.append({"a": round(a, 3), "b": round(b, 3), "w": [{"t": w["t"], "at": w["s"], "k": 1 if key(w["i"], w) else 0} for w in g]})

norm = lambda s: s.lower().strip(".,?:…!")
def at(text, n=1, after=0):
    c = 0
    for w in words:
        if w["s"] >= after and norm(w["t"]) == norm(text):
            c += 1
            if c == n: return w["s"]
    raise SystemExit(f"word not found: {text} #{n}")

T = {"kedah": at("Kedah"), "kelantan": at("Kelantan"), "terengganu": at("Terengganu"), "hantar": at("hantar"), "emas1": at("emas"), "raja": at("ke raja"),
     "hari1": at("Hari"), "malaysia": at("Malaysia"), "apa": at("Apa"), "satu1": at("Satu"), "tt1": at("tandatangan"), "tahun1": at("tahun", 2), "y1909": at("1909"),
     "emas_tu": at("Emas", 1, 11), "bunga": at("bunga"), "perak": at("perak"), "setiap": at("setiap"), "sejarawan": at("Sejarawan"), "persahabatan": at("persahabatan"),
     "atau": at("atau"), "naungan": at("naungan"),
     "mac": at("Sepuluh"), "y1909b": at("1909", 2), "british1": at("British"), "tt2": at("tandatangan", 2), "bangkok": at("Bangkok"), "serahkan": at("serahkan"),
     "kedah2": at("Kedah", 2), "kelantan2": at("Kelantan", 2), "terengganu2": at("Terengganu", 2), "perlis": at("Perlis"), "british2": at("British", 2),
     "sebagai": at("Sebagai"), "pertukaran": at("pertukaran"), "lepaskan": at("lepaskan"), "mahkamah": at("mahkamahnya"),
     "garisan": at("Garisan"), "dilukis": at("dilukis"), "sungai1": at("Sungai"), "kelantan3": at("Kelantan", 3), "setul": at("Setul"), "kekal1": at("kekal"),
     "hari2": at("Hari", 2), "satun": at("Satun"), "patani1": at("Patani"), "kekal2": at("kekal", 2),
     "tahun1943": at("Tahun", 1, 49), "y1943": at("1943"), "jepun": at("Jepun"), "thailand": at("Thailand"), "dua_tahun": at("Dua"), "perang": at("perang"), "kembali": at("kembali"),
     "dan_hari": at("Dan", 1, 57), "sempadan8": at("sempadan", 3), "n600": at("600"), "perlis2": at("Perlis", 2), "kelantan4": at("Kelantan", 4), "masih8": at("masih", 1, 61),
     "perjanjian8": at("perjanjian", 2), "y1909c": at("1909", 3),
     "di_dua": at("Di", 1, 64), "tebing": at("tebing"), "golok9": at("Golok", 2), "orang": at("orang"), "patani2": at("Patani", 2), "loghat": at("loghat"), "juadah": at("juadah"),
     "tapi": at("tapi"), "pasport": at("pasport"), "satu_sungai": at("Satu", 2), "dua_negara": at("dua", 1, 74), "kau": at("Kau"), "seberang": at("seberang"), "komen": at("Komen")}
END_VO = words[-1]["e"]; T["end_vo"] = END_VO
DUR = round(END_VO + 3.0, 2)
js = "// generated by tools/build_story.py — do not edit by hand\n"
js += f"export const DURATION = {DUR};\nexport const VO_LEN = {d.get('duration', END_VO) if isinstance(d, dict) else END_VO};\n"
js += "export const T = " + json.dumps(T) + ";\nexport const CAPS = " + json.dumps(caps, ensure_ascii=False) + ";\n"
open(os.path.join(ROOT, "assets", "story.js"), "w").write(js)
for c in caps: print(f'{c["a"]:6.2f}-{c["b"]:6.2f}  ' + " ".join(("*" if w["k"] else "") + w["t"] for w in c["w"]))
print("DURATION", DUR); print(json.dumps(T))
