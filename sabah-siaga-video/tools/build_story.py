#!/usr/bin/env python3
"""Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

# exact fixes by transcript token index (the VO follows SCRIPT.md word for word; whisper only misspells it)
RAW = [w["text"] for w in W]
FIX = {"kesabah.": "ke Sabah.", "Betul.": "Betul\u2026", "Ketipu.": "ke tipu?", "Jawapannya,": "Jawapannya:", "Dizember,": "Disember,", "80": "8.40", "boat": "bot", "Lahat": "Lahad",
       "Rifal.": "Raifal.", "grenat.": "grenad.", "jacket": "jaket", "angkota": "anggota", "Gavinor": "Gabenor", "pulak": "pula", "Engen": "enjin", "bersuara.": "bersuara:", "balas.": "balas:",
       "sabah.": "Sabah.", "sabah": "Sabah", "sabah?": "Sabah?", "dikerah.": "dikerah?", "Comment": "Komen", "rasa": "rasa,", "tujuh": "7", "Tuntutan": "tuntutan"}
JOIN = {("Tawi", "Tawi"): "Tawi-Tawi"}
_W = []
for w in W:
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    _W.append(dict(w))
W = _W
for k in range(1, len(W)):
    if W[k]["text"] == "Mereka" and W[k - 1]["text"] == "bersuara.": W[k]["text"] = "mereka"
    if W[k]["text"] == "ada" and W[k - 1]["text"] == "Yang": W[k]["text"] = "ada,"
    if W[k]["text"] == "Kawalan": W[k - 1]["text"] = "bersedia,"; W[k]["text"] = "kawalan"
DROP = set(); DISPLAY = {}
KEY = {"dikerah", "dikerah?", "tipu?", "ke tipu?", "salah", "faham.", "8.40", "Lahad", "Datu.", "7", "Raifal.", "grenad.", "pistol.", "peluru.", "pelik,", "polis", "tersasar.", "rosak.", "15", "penjara.",
       "Seorang.", "habis?", "tuntutan", "aman.", "berasas.", "selesai.", "bersedia,", "diperketat.", "dihantar?", "tak jumpa", "jumpa", "pengumuman", "minta", "perang.", "tipu", "berjaga-jaga.", "patut", "Komen"}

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
  "tentera1": at("Tentera"), "dikerah": at("dikerah"), "betul": at("Betul"), "tipu": at("ke tipu"), "separuh": at("separuh"), "salah": at("salah"),
  "d8": at("8"), "pukul": at("8.40"), "bot": at("bot"), "tanjung": at("Tanjung"), "tujuh": at("7"), "yang": at("Yang"), "dijumpai": at("dijumpai"), "pukat": at("pukat"), "raifal": at("Raifal"),
  "grenad": at("Pelancar"), "pistol": at("Tiga"), "jaket": at("jaket"), "peluru": at("peluru"), "lagi": at("Lagi", 2), "dua": at("dua"), "polis": at("polis"), "mereka": at("Mereka", 2), "tersasar": at("tersasar"),
  "gabenor": at("Gabenor"), "enjin": at("enjin"), "d17": at("17"), "mengaku": at("mengaku"), "n15": at("15"), "penjara": at("penjara"), "seorang": at("Seorang"),
  "ingat": at("Ingat"), "habis": at("habis"), "d23": at("6"), "filipina": at("Filipina", 3), "pernah": at("pernah"), "tuntutan": at("tuntutan"), "guna": at("guna"), "wisma": at("Wisma"), "berasas": at("berasas"),
  "status": at("Status"), "selesai": at("selesai"), "jadi": at("Jadi"), "panglima": at("Panglima"), "anggota": at("anggota", 2), "bersedia": at("bersedia"), "kawalan": at("kawalan"), "ketat": at("diperketat"), "tapi": at("Tapi", 2),
  "dihantar": at("dihantar"), "setakat": at("Setakat"), "jumpa": at("jumpa"), "ada": at("ada"), "minta": at("minta"), "jadi2": at("Jadi", 2), "perang": at("perang"), "tapi3": at("Tapi", 3), "bulat": at("bulat-bulat"),
  "cuma": at("Cuma"), "jaga": at("berjaga-jaga"), "korang": at("Korang"), "patut": at("patut"), "tambah": at("tambah", 2), "komen": at("Komen"),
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
