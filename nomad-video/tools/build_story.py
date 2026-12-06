#!/usr/bin/env python3
"""Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

FIX = {"nomor": "nombor", "index": "indeks", "december": "Disember", "2.940.": "RM2,940.", "1.800": "RM1,800", "surga,": "syurga,", "surga": "syurga",
       "Koment,": "Komen,", "ketak": "ke tak", "ok.": "OK.", "3,": "3,", "36": "36", "12": "12"}
JOIN = {("antara", "bangsa,"): "antarabangsa,"}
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
KEY = {"nombor": 3, "satu": 3, "dunia.": 3, "bukan": 1, "kita.": 1, "Rumavi.": 2, "192": 2, "3,": 3, "Estonia": 2, "Singapura.": 2, "pesara": 3, "digital": 3, "nomad,": 3,
       "juara": 3, "murah,": 2, "sedap.": 2, "bagus,": 2, "khas": 2, "tunggu,": 1, "36": 3, "ribu": 3, "dolar": 3, "12": 3, "ringgit": 3, "RM2,940.": 1, "Kelantan,": 1,
       "RM1,800": 1, "je.": 1, "Patutlah": 3, "syurga,": 3, "syurga": 1, "Komen,": 3, "negeri": 3, "gaji": 3}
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
    if w["s"] > 58 and w["t"] in ("je.", "luar"): w["t"] = "je?" if w["t"] == "je." else w["t"]; w["kk"] = 1
    if w["t"] == "satu" and w["s"] > 4: w["kk"] = -1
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
    if cur and (len(cand) > 26 or (w["s"] > 59 and w["t"] in ("dan", "cukup", "untuk"))): flush()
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
  "menang": at("menang"), "tapi1": at("Tapi"), "kita1": at("kita"), "ada": at("Ada"), "rumavi": at("Rumavi"), "n192": at("192"), "pindah": at("pindah"),
  "keseluruhan": at("Keseluruhan"), "n3": at("3"), "estonia": at("Estonia"), "singapura": at("Singapura"), "tapi2": at("Tapi", 2), "pesara": at("pesara"),
  "nomad": at("nomad"), "juara": at("juara"), "kenapa": at("Kenapa"), "hidup": at("Hidup"), "makan": at("makan"), "hospital": at("Hospital"), "harga": at("harga"),
  "visa": at("Visa"), "tunggu": at("tunggu"), "visa2": at("visa", 2), "disember": at("Disember"), "pendapatan": at("pendapatan"), "n36": at("36"), "setahun": at("setahun"),
  "itu": at("Itu"), "n12": at("12"), "gaji": at("Gaji"), "median": at("median"), "rm2940": at("RM2,940"), "kelantan": at("Kelantan"), "rm1800": at("RM1,800"),
  "patutlah": at("Patutlah"), "gajidolar": at("gaji", 2), "belanja": at("belanja"), "kita2": at("Kita", 4), "belanja2": at("belanja", 2), "jadi": at("Jadi"),
  "syurga": at("syurga"), "atau": at("atau"), "syurga2": at("syurga", 2), "luar2": at("luar", 2), "komen": at("Komen"), "cukup": at("cukup"),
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
