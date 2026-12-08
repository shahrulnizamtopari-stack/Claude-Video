#!/usr/bin/env python3
"""Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

FIX = {"mosaat": "Mossad", "mosaat.": "Mossad.", "pehak": "pihak", "thai": "Thai", "billion": "bilion", "Stakat": "Setakat", "Patani,": "Pattani,", "Naratiwat.": "Narathiwat.",
       "didawa": "didakwa", "culit": "culik", "Palestine": "Palestin", "agent": "agen", "dipeketat.": "diperketat.", "Comment": "Komen", "Selatan": "selatan",
       "pintu": "pintu…", "dibesarkan.": "dibesarkan?"}
JOIN = {("Koh,", "Samui"): "Koh Samui", ("1.6", "billion"): "1.6 bilion"}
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
# 1 = red (threat / no proof), 2 = blue (Malaysia-Thailand / fact), 3 = yellow (number / key idea)
KEY = {"amaran.": 1, "Mossad": 1, "Mossad.": 1, "3-4": 3, "ganda.": 3, "Bangkok.": 2, "janji": 2, "tindakan.": 2, "utara": 2, "tanah": 3, "Bangkok,": 2, "Phuket": 2,
       "Phuket,": 2, "Koh Samui": 2, "sempadan": 1, "kita.": 0, "serbu.": 2, "96": 3, "15": 3, "1.6 bilion": 3, "baht.": 3, "tunggu.": 1, "takde": 1, "bukti": 1,
       "Yala,": 2, "Pattani,": 2, "Narathiwat.": 2, "pernah": 1, "kena.": 1, "2022,": 3, "11": 3, "culik": 1, "asing.": 1, "diperketat.": 2, "ancaman": 1, "betul": 1,
       "dibesarkan?": 2, "Komen": 3}
SOFT = {"China"}  # only key inside specific beats (handled below by index)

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
  "amaran": at("amaran"), "aktiviti": at("Aktiviti"), "n34": at("3-4"), "ganda": at("ganda"), "tahun34": at("3-4", 2), "semalam": at("Semalam"), "janji": at("janji"), "anwar1": at("Anwar"),
  "bangkok1": at("Bangkok"), "thailand1": at("Thailand"), "jadi1": at("Jadi"), "utara": at("utara"), "menurut": at("Menurut"), "israel1": at("Israel"), "tanah1": at("tanah"),
  "bangkok2": at("Bangkok", 2), "phuket1": at("Phuket"), "selatan": at("selatan"), "risikan": at("Risikan"), "phuket2": at("Phuket", 2), "samui": at("Koh Samui"),
  "sempadan1": at("sempadan"), "serbu": at("serbu"), "n96": at("96"), "thai": at("Thai"), "n15": at("15"), "warga": at("warga"), "nilai": at("Nilai"), "n16": at("1.6 bilion"),
  "tapi1": at("Tapi"), "tunggu": at("tunggu"), "takde1": at("takde"), "mossad2": at("Mossad", 2), "sendiri": at("sendiri"), "takde2": at("takde", 2), "yala": at("Yala"),
  "pattani": at("Pattani"), "narathiwat": at("Narathiwat"), "tapi2": at("Tapi", 2), "pernah": at("pernah"), "n2022": at("2022"), "n11": at("11"), "culik": at("culik"),
  "palestin": at("Palestin"), "polis": at("Polis"), "diupah": at("diupah"), "agen": at("agen"), "sekarang": at("Sekarang"), "kawalan": at("kawalan"), "jadi2": at("Jadi", 3),
  "ancaman": at("ancaman"), "atau": at("atau"), "sengaja": at("sengaja"), "komen": at("Komen"),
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
