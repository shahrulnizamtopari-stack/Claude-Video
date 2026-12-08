#!/usr/bin/env python3
"""(sarawak-bi-video) Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = [dict(w) for w in (d if isinstance(d, list) else d["words"])]

# pair joins: "Putra Jaya" -> "Putrajaya", "Taik Tiraf," -> "tak iktiraf,"
JOIN = {("Putra", "Jaya"): "Putrajaya", ("Taik", "Tiraf,"): "tak iktiraf,"}
_W = []
for w in W:
    if _W and (_W[-1]["text"], w["text"]) in JOIN:
        _W[-1] = {**_W[-1], "text": JOIN[(_W[-1]["text"], w["text"])], "end": w["end"]}; continue
    _W.append(w)
W = _W
FIX = {"Serawak": "Sarawak", "Serawak,": "Sarawak,", "Inggris": "Inggeris", "Inggris.": "Inggeris.", "adenan": "Adenan", "pentabiran,": "pentadbiran,",
       "perlembagaan": "Perlembagaan", "perkara": "Perkara", "Dun": "DUN", "Milit": "milik", "Universiti": "universiti", "Awam,": "awam,", "kabinet": "Kabinet",
       "negara.": "negara?", "Tapi": "Tapi"}
words = []
for i, w in enumerate(W):
    t = FIX.get(w["text"], w["text"])
    words.append({"t": t, "s": round(w["start"], 3), "e": round(w["end"], 3)})
for k in range(len(words) - 1):  # "bahasa Inggeris/Melayu" -> "Bahasa ..."
    if words[k]["t"] == "bahasa" and words[k + 1]["t"].strip(".,").lower() in ("inggeris", "melayu"): words[k]["t"] = "Bahasa"
words[-3]["t"], words[-2]["t"] = "Komen", "kat"  # "komen ke bawah." -> "Komen kat bawah."

KEY = {"Bahasa", "Inggeris.", "Inggeris", "UEC", "2015.", "Bijak", "lari", "Adenan", "Satem", "Perkara", "161,", "DUN", "percuma.", "perpaduan.", "patriotik.",
       "Kabinet", "setuju", "Sejarah.", "wajib", "sendiri.", "ikut", "patuh?", "Komen"}
key = lambda w: w["t"] in KEY

groups, cur = [], []
def flush():
    global cur
    if cur: groups.append(cur); cur = []
for w in words:
    if cur and len(" ".join(x["t"] for x in cur + [w])) > 30: flush()
    cur.append(w)
    if re.search(r"[.…?!:]$", w["t"]) or (w["t"].endswith(",") and len(" ".join(x["t"] for x in cur)) > 12): flush()
flush()
WEAK = {"di", "ke", "dan", "Dan", "yang", "dari", "tak", "dengan", "Bahasa", "bahasa", "Adenan", "Universiti", "universiti", "Tahun", "Tapi", "Perkara", "lulus", "boleh", "pada", "atau", "dah", "jejas", "milik"}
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
    caps.append({"a": round(a, 3), "b": round(b, 3), "w": [{"t": w["t"], "at": w["s"], "k": 1 if key(w) else 0} for w in g]})

norm = lambda s: s.lower().strip(".,?:…!")
def at(text, n=1, after=0):
    c = 0
    for w in words:
        if w["s"] >= after and norm(w["t"]) == norm(text):
            c += 1
            if c == n: return w["s"]
    raise SystemExit(f"word not found: {text} #{n}")

T = {"sijil": at("Sijil"), "sejak": at("sejak"), "bijak": at("Bijak"), "tahun2015": at("Tahun"), "adenan": at("Adenan"), "rasmi2": at("rasmi", 2), "sarawak_tuduh": at("Sarawak", 1, at("Melayu")),
     "tolak": at("tolak"), "tapi1": at("Tapi"), "perkara": at("Perkara"), "lindungi": at("lindungi"), "selagi": at("Selagi"), "disekat": at("disekat"), "tahun_ni": at("Tahun", 2),
     "uec2": at("UEC", 1, at("lepasan")), "masuk": at("masuk"), "percuma": at("percuma"), "pengkritik": at("Pengkritik"), "perpaduan": at("perpaduan"), "pemimpin": at("Pemimpin"),
     "patriotik": at("patriotik"), "tapi2": at("Tapi", 2), "kabinet": at("Kabinet"), "laluan": at("laluan"), "syarat": at("syarat"), "spm": at("SPM"), "sejarah": at("Sejarah"),
     "dan_sw": at("Dan", 1, at("Sejarah")), "wajib": at("wajib"), "graduat": at("bergraduat"), "pilih": at("pilih"), "persoalan": at("Persoalannya"), "ikut": at("ikut"),
     "patuh": at("patuh"), "komen": at("Komen"),
     "inggeris1": at("Inggeris"), "putrajaya": at("Putrajaya"), "iktiraf": at("tak iktiraf"), "y2015a": at("2015"), "atau1": at("atau"), "lari": at("lari"), "negara": at("negara"),
     "satem": at("Satem"), "melayu1": at("Melayu"), "dituduh": at("dituduh"), "kebangsaan": at("kebangsaan"), "n161": at("161"), "dun": at("DUN"), "luluskan": at("luluskan"),
     "lepasan": at("lepasan"), "univ1": at("universiti"), "milik": at("milik"), "jejas": at("jejas"), "dilabel": at("dilabel"), "mei": at("Mei"), "setuju": at("setuju"),
     "univ2": at("universiti", 2), "lulus": at("lulus"), "bm2": at("Bahasa", 1, at("SPM")), "bm3": at("Bahasa", 1, at("Dan", 1, at("Sejarah"))), "sendiri3": at("sendiri", 1, at("pilih")),
     "negeri": at("negeri"), "atau_last": at("atau", 1, at("ikut"))}
END_VO = words[-1]["e"]; T["end_vo"] = END_VO
DUR = round(END_VO + 3.0, 2)
js = "// generated by tools/build_story.py — do not edit by hand\n"
js += f"export const DURATION = {DUR};\nexport const VO_LEN = {d.get('duration', END_VO) if isinstance(d, dict) else END_VO};\n"
js += "export const T = " + json.dumps(T) + ";\nexport const CAPS = " + json.dumps(caps, ensure_ascii=False) + ";\n"
open(os.path.join(ROOT, "assets", "story.js"), "w").write(js)
for c in caps: print(f'{c["a"]:6.2f}-{c["b"]:6.2f}  ' + " ".join(("*" if w["k"] else "") + w["t"] for w in c["w"]))
print("DURATION", DUR); print(json.dumps(T))
