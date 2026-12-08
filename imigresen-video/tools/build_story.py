#!/usr/bin/env python3
"""(imigresen-video) Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

FIX = {"Semenanjong": "Semenanjung", "Semenanjong,": "Semenanjung,", "Serawak": "Sarawak", "Serawak.": "Sarawak.", "counter": "kaunter", "immigration,": "imigresen,", "immigration": "imigresen",
       "Ini": "Ni", "yaitu": "iaitu", "benting": "benteng", "tim": "team", "Comment": "Komen", "kekal": "KEKAL", "buka": "BUKA", "Kawalan": "kawalan", "Sempadan": "sempadan", "Baru": "baru",
       "perjanjian": "Perjanjian", "perkara": "Perkara", "1963": "1963,", "kerja?": "kerja?", "masuk.": "masuk."}
JOIN = {}
_W = []
for w in W:
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    _W.append(dict(w))
W = _W
# split "paslawatan" -> "pas lawatan"
_W = []
for w in W:
    m = re.match(r"^paslawatan(\W*)$", w["text"])
    if m:
        mid = (w["start"] + w["end"]) / 2
        _W += [{**w, "text": "pas", "end": mid}, {**w, "text": "lawatan" + m.group(1), "start": mid}]
    else: _W.append(w)
W = _W
DROP = set()
DISPLAY = {}
KEY = {"masuk.", "imigresen,", "lain.", "autonomi", "1963,", "20", "18", "sebelum", "kertas", "halang", "30", "90", "permit.", "bila-bila", "masa.", "pelancong",
       "Borneo.", "benteng", "terakhir", "tanah,", "identiti", "kerja", "tangguhkan", "terhakis.", "mana?", "KEKAL", "BUKA", "pengalaman"}
SOFT = set()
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
  "kau": at("Kau"), "dua": at("dua"), "masuk1": at("masuk", 1), "orang": at("Orang"), "sabah1": at("Sabah"), "sarawak1": at("Sarawak"), "kaunter": at("kaunter"), "tunjuk": at("tunjuk"),
  "ic": at("IC"), "pas1": at("pas"), "macam": at("Macam"), "ni_bukan": at("Ni"), "kuasa1": at("Kuasa"), "perjanjian": at("perjanjian"), "y1963": at("1963"), "n20": at("20"), "n18": at("18"),
  "syarat2": at("Syarat", 2), "sebelum": at("sebelum"), "dan_kuasa": at("Dan", 3), "kertas": at("kertas"), "sarawak_halang": at("Sarawak", 3), "halang": at("halang"), "n30": at("30"),
  "ahli": at("ahli"), "aktivis": at("aktivis"), "yang_ramai": at("Yang", 3), "pas2": at("pas", 2), "n90": at("90"), "nak": at("Nak"), "permit": at("permit"), "tapi_orang": at("Tapi", 2),
  "bila": at("bila-bila"), "bagi1": at("Bagi", 2), "pelancong": at("pelancong"), "tapi_cuba": at("Tapi", 3), "borneo": at("Borneo"), "bagi2": at("Bagi", 3), "benteng": at("benteng"),
  "tanah": at("tanah"), "identiti": at("identiti"), "peluang": at("peluang"), "sebab1": at("Sebab"), "tahun": at("tahun"), "tangguhkan": at("tangguhkan"), "agensi": at("agensi"),
  "risau": at("risau"), "terhakis": at("terhakis"), "jadi": at("Jadi"), "mana": at("mana"), "kekal": at("KEKAL"), "buka": at("BUKA"), "orang_sabah": at("Orang", 4), "pengalaman": at("pengalaman"),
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
