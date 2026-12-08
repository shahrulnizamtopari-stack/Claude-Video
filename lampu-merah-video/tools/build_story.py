#!/usr/bin/env python3
"""lampu-merah-video. Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

FIX = {"disimpang": "di simpang", "hospital": "Hospital", "pantai,": "Pantai,", "air": "Ayer", "Air": "Ayer", "keroh,": "Keroh,",
       "RX-300": "RX300", "perguamnya,": "peguamnya,", "Magistrat": "Majistret", "Saksian": "Seksyen", "berat.": "berat?",
       "Comment": "Komen", "perkara,": "perkara:", "kesalahan,": "kesalahan:", "Rumah": "Rumah", "Malaysia": "Malaysia"}
JOIN = {("di", "pandu"): "dipandu", ("kedua", "ku."): "Keduaku."}
_W = []
for w in W:
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    _W.append(dict(w))
W = _W
# "Satu lepas" is "Sabtu lepas"
for k in range(len(W) - 1):
    if W[k]["text"] == "Satu" and W[k + 1]["text"] == "lepas,": W[k]["text"] = "Sabtu"
# numbers: show as digits in captions
DROP = set()
DISPLAY = {"41": "41(1)"}
KEY = {"merah.", "nyawa", "melayang.", "Ayer", "Keroh,", "Lexus", "RX300", "langgar", "Muhammad", "Helmi,", "meninggal", "Enam", "kenderaan",
       "Siapa", "ni?", "ditanggung", "MM2H", "Keduaku.", "didakwa", "laju", "kematian,", "penjara", "sepuluh", "mengaku", "tidak", "bersalah.",
       "jamin", "pasport", "digantung.", "Januari.", "keadilan.", "cukup", "berat?"}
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
WEAK = {"Kalau", "di", "ke", "dan", "yang", "dari", "untuk", "satu", "Satu", "bawah", "sebuah", "Sebuah", "seorang", "Dia", "dia", "Ia", "Pada", "lima", "dua"}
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
  "satu": at("Satu"), "merah": at("merah"), "nyawa": at("nyawa"), "melayang": at("melayang"), "sabtu": at("Sabtu"), "empat": at("empat"),
  "simpang": at("di simpang"), "hospital": at("Hospital"), "ayer": at("Ayer"), "melaka": at("Melaka"), "sebuah": at("Sebuah"), "lexus": at("Lexus"),
  "pelajar": at("pelajar"), "bangladesh": at("Bangladesh"), "dipercayai": at("dipercayai"), "langgar": at("langgar"), "merah2": at("merah", 2),
  "merempuh": at("merempuh"), "muhammad": at("Muhammad"), "pengawal": at("pengawal"), "meninggal": at("meninggal"), "enam": at("Enam"),
  "dua": at("dua"), "cedera": at("cedera"), "siapa": at("Siapa"), "pemandu": at("pemandu"), "menurut": at("Menurut"), "ditanggung": at("ditanggung"),
  "dua2": at("dua", 2), "visa": at("visa"), "isnin": at("Isnin"), "didakwa": at("didakwa"), "mahkamah": at("Mahkamah"), "memandu": at("memandu"),
  "laju": at("laju"), "kematian": at("kematian"), "seksyen": at("Seksyen"), "kalau": at("Kalau"), "penjara": at("penjara"), "sepuluh": at("sepuluh"),
  "denda": at("denda"), "hilang": at("hilang"), "lima3": at("lima", 3), "mengaku": at("mengaku"), "diikat": at("Diikat"), "pasport": at("pasport"),
  "lesen2": at("lesen", 2), "kes": at("Kes"), "januari": at("Januari"), "keluarga": at("Keluarga"), "keadilan": at("keadilan"), "pada": at("Pada"),
  "hukuman": at("hukuman"), "berat": at("berat"), "komen": at("Komen"),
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
