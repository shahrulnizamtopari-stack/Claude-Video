#!/usr/bin/env python3
"""Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

FIX = {"shabu": "syabu,", "syndikat": "sindiket", "didawa.": "didakwa.", "istri.": "isteri.", "istri": "isteri", "itu": "tu,",
       "Dezember,": "Disember,", "kesabah": "ke Sabah", "serawak.": "Sarawak.", "sabah": "Sabah,", "Comment": "Komen",
       "pangkalan": "Pangkalan", "udara": "Udara", "Polis": "polis", "lagi": "lagi", "Subang": "Subang"}
JOIN = {}
_W = []
for w in W:
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    _W.append(dict(w))
W = _W
# sentence-initial "Polis" stays capitalised
for k, w in enumerate(W):
    if w["text"] == "Polis" and (k == 0 or W[k - 1]["text"][-1] in ".?"): w["keepcap"] = 1
DROP = set()
DISPLAY = {}
KEY = {"tertangkap.", "97", "syabu,", "Subang", "21", "2024.", "26", "ditahan.", "8", "didakwa.", "luar", "negara.", "Indonesia",
       "haram.", "Tarakan,", "Kalimantan", "Utara.", "Tawau.", "diserahkan", "terdekat.", "diburu.", "10", "kontena", "kapal",
       "bersalah.", "tertangkap", "tak?", "TUDM", "TUDM,", "ditahan", "Disember,", "9"}
SOFT = {"China"}  # only key inside specific beats (handled below by index)

words = []
for i, w in enumerate(W):
    t = w["text"]
    if t in DROP:
        words[-1]["e"] = w["end"]; continue
    t = t if w.get("keepcap") else FIX.get(t, t); t = DISPLAY.get(t, t)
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
    if re.search(r"[.…?]$", w["t"]) or (w["t"].endswith(",") and len(" ".join(x["t"] for x in cur)) > 12): flush()
flush()
# never end a group on a weak word
WEAK = {"Istana", "Menteri", "Pulau", "di", "ke", "dan", "yang", "dari", "untuk", "satu", "ada", "tak", "kod", "supaya", "salah"}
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
        if w["t"].lower().strip(".,?") == text.lower().strip(".,?"):
            c += 1
            if c == n: return w["s"]
    raise SystemExit(f"word not found: {text} #{n}")

T = {
  "tiga": at("Tiga"), "lari1": at("lari"), "pecah": at("pecah"), "sekarang": at("Sekarang"), "tangkap1": at("tertangkap"),
  "ingat": at("Ingat"), "k97": at("97"), "syabu": at("syabu"), "subang": at("Subang"), "bulan": at("bulan"),
  "polis1": at("Polis"), "sindiket": at("sindiket"), "aset2": at("aset", 2), "s21": at("21"), "kali": at("kali"), "y2024": at("2024"),
  "setakat": at("Setakat"), "s26": at("26"), "ditahan1": at("ditahan"), "s9": at("9"), "tudm2": at("TUDM", 2), "s8": at("8"), "didakwa": at("didakwa"),
  "tapi1": at("Tapi"), "dalangnya": at("dalangnya"), "luar1": at("luar"), "seorang2": at("Seorang", 2), "politik": at("politik"),
  "sepasang": at("sepasang"), "polis2": at("Polis", 2), "indonesia": at("Indonesia"), "haram": at("haram"),
  "d9": at("9", 2), "risikan": at("risikan"), "dalang": at("Dalang"), "ditahan2": at("ditahan", 2), "tarakan": at("Tarakan"),
  "kalimantan": at("Kalimantan"), "tak1": at("Tak"), "tawau": at("Tawau"), "dia": at("Dia"), "diserahkan": at("diserahkan"),
  "terdekat": at("terdekat"), "dua": at("Dua"), "isteri2": at("isteri", 2), "diburu": at("diburu"), "dipercayai": at("Dipercayai"),
  "luar2": at("luar", 2), "polis5": at("Polis", 5), "s10": at("10"), "sel": at("sel"), "kontena": at("kontena"),
  "sabah": at("ke Sabah"), "sarawak": at("Sarawak"), "yang2": at("Yang", 2), "bersalah": at("bersalah"), "tapi2": at("Tapi", 2),
  "korang": at("korang"), "tangkap2": at("tertangkap", 2), "komen": at("Komen"),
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
