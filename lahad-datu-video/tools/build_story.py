#!/usr/bin/env python3
"""Transcript -> assets/story.js (DURATION, named beat times T, caption groups CAPS). VO is NOT sped up.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = [dict(w) for w in (d if isinstance(d, list) else d["words"])]

# multi-word -> one display token (numbers as digits)
SEQ = [(["lapan", "ratus", "tiga", "puluh", "lapan"], "838"), (["tiga", "puluh", "empat"], "34"),
       (["enam", "puluh"], "60"), (["seratus", "dua", "puluh"], "120"), (["lima", "belas"], "15")]
FIX = {"Lahat": "Lahad", "Desember,": "Disember,", "tentera": "Tentera", "darat": "Darat", "ditawi-tawi.": "di Tawi-Tawi.",
       "Bonggao,": "Bongao,", "Bonggao": "Bongao", "dibasilan": "di Basilan", "governor": "Gabenor", "tawi-tawi,": "Tawi-Tawi",
       "tujuh": "Tujuh", "lelaki,": "lelaki.", "api,": "api.", "peluru,": "peluru.", "daripadanya": "daripadanya…",
       "malam,": "malam.", "Hukuman,": "Hukuman:", "2013.": "2013.", "ini,": "ni,", "Hari": "Hari", "itu,": "tu,", "itu": "tu"}
words = []
i = 0
while i < len(W):
    done = False
    for seq, disp in SEQ:
        n = len(seq)
        if [x["text"].lower().strip(".,?") for x in W[i:i + n]] == seq:
            tail = re.sub(r"^[^.,?]*", "", W[i + n - 1]["text"])
            words.append({"t": disp + tail, "s": W[i]["start"], "e": W[i + n - 1]["end"]}); i += n; done = True; break
    if done: continue
    words.append({"t": W[i]["text"], "s": W[i]["start"], "e": W[i]["end"]}); i += 1
raya = 0
for w in words:
    if w["t"].startswith("raya"):
        raya += 1
        if raya == 2: w["t"] = "rayu"
    w["t"] = FIX.get(w["t"], w["t"])
    w["s"], w["e"] = round(w["s"], 3), round(w["e"], 3)

KEY = {"Tujuh", "838", "polis", "Filipina.", "pintas", "Lahad", "Datu.", "senapang,", "pistol,", "34", "dua", "hanyut",
       "timur", "laut", "barat,", "120", "Basilan", "perairan", "trauma", "2013.", "mengaku", "salah.", "15", "disebat.",
       "rayu", "pulang.", "penuh?", "Sitangkai", "Bongao,"}
def key(k, w):
    if w["t"] == "dua": return k in (0,)
    return w["t"] in KEY

groups, cur = [], []
def flush():
    global cur
    if cur: groups.append(cur); cur = []
for w in words:
    cand = " ".join(x["t"] for x in cur + [w])
    if cur and len(cand) > 26: flush()
    cur.append(w)
    if re.search(r"[.…?:]$", w["t"]) or (w["t"].endswith(",") and len(" ".join(x["t"] for x in cur)) > 12): flush()
flush()
WEAK = {"di", "ke", "dan", "yang", "dari", "untuk", "ada", "tak", "nak", "dalam", "dengan", "lebih", "kira-kira", "Lahad", "Tanjung", "atau", "kat"}
for k in range(len(groups) - 1):
    while groups[k] and groups[k][-1]["t"] in WEAK and len(groups[k]) > 1:
        groups[k + 1].insert(0, groups[k].pop())
k = 1
txt = lambda g: " ".join(x["t"] for x in g)
while k < len(groups):
    if (len(groups[k]) == 1 or len(txt(groups[k])) <= 8) and len(txt(groups[k - 1] + groups[k])) <= 30:
        groups[k - 1] += groups.pop(k)
    else: k += 1
caps = []
for k, g in enumerate(groups):
    a = g[0]["s"] - 0.08
    b = groups[k + 1][0]["s"] - 0.08 if k + 1 < len(groups) else g[-1]["e"] + 1.2
    caps.append({"a": round(a, 3), "b": round(b, 3), "w": [{"t": w["t"], "at": w["s"], "k": 1 if (w["t"] in KEY and not (w["t"] == "dua" and w["s"] > 8)) else 0} for w in g]})

def at(text, n=1):
    c = 0
    for w in words:
        if w["t"].lower().strip(".,?:…") == text.lower().strip(".,?:…"):
            c += 1
            if c == n: return w["s"]
    raise SystemExit(f"word not found: {text} #{n}")
T = {
 "tujuh": at("Tujuh"), "enam": at("enam"), "k838": at("838"), "dua1": at("dua"), "polis1": at("polis"), "filipina1": at("Filipina"),
 "lapan": at("Lapan"), "malam": at("malam"), "tentera": at("Tentera"), "pintas": at("pintas"), "pantai": at("pantai"), "tanjung": at("Tanjung"),
 "dalam1": at("Dalam"), "senapang": at("senapang"), "pistol": at("pistol"), "k34": at("34"), "kelopak": at("kelopak"),
 "polis2": at("polis", 2), "dua2": at("dua", 2), "bertugas": at("bertugas"), "tawi1": at("di Tawi-Tawi"),
 "kata1": at("Kata"), "sitangkai": at("Sitangkai"), "bongao1": at("Bongao"), "enjin": at("enjin"), "hanyut": at("hanyut"), "malaysia1": at("Malaysia"),
 "tapi1": at("Tapi"), "peta": at("peta"), "bongao2": at("Bongao", 2), "timur": at("timur"), "k60": at("60"), "lahad2": at("Lahad", 2),
 "barat": at("barat"), "k120": at("120"), "mahkamah": at("mahkamah"), "basilan": at("di Basilan"), "sangka": at("sangka"), "perairan2": at("perairan", 2),
 "pendakwa": at("Pendakwa"), "trauma": at("trauma"), "pencerobohan": at("pencerobohan"), "y2013": at("2013"),
 "hari": at("Hari"), "mengaku": at("mengaku"), "hukuman": at("Hukuman"), "k15": at("15"), "lima": at("lima"), "disebat": at("disebat"),
 "tapi3": at("Tapi", 2), "gabenor": at("Gabenor"), "rayu": at("rayu"), "pulang1": at("pulang"), "katanya": at("Katanya"),
 "pada": at("Pada"), "dihantar": at("dihantar"), "jalani": at("jalani"), "penuh": at("penuh"), "komen": at("Komen"),
}
END_VO = words[-1]["e"]; T["end_vo"] = END_VO
DUR = round(END_VO + 3.0, 2)
js = "// generated by tools/build_story.py — do not edit by hand\n"
js += f"export const DURATION = {DUR};\n"
js += "export const T = " + json.dumps(T) + ";\n"
js += "export const CAPS = " + json.dumps(caps, ensure_ascii=False) + ";\n"
open(os.path.join(ROOT, "assets", "story.js"), "w").write(js)
for c in caps: print(f'{c["a"]:6.2f}-{c["b"]:6.2f}  ' + " ".join(("*" if w["k"] else "") + w["t"] for w in c["w"]))
print("DURATION", DUR, T)
