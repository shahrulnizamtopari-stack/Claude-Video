#!/usr/bin/env python3
"""Transcript -> assets/story.js: caption groups (spelling fixed, key words marked) and named beat times.
VO is NOT sped up for this film (user: "takyah lajukan VO"), so transcript times are used as they are.
Run after every new voiceover: python3 tools/build_story.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
W = d if isinstance(d, list) else d["words"]

FIX = {"Shabu": "syabu", "ketua": "Ketua", "polis": "polis", "negara": "Negara", "syndikat": "sindiket", "kelabuan": "ke Labuan",
       "semenanjung": "Semenanjung", "tawau,": "Tawau,", "segi": "Segi", "emas.": "Emas.", "Upahnya,": "Upahnya?",
       "dipercayai,": "dipercayai", "bag": "beg", "istri": "isteri", "didawa.": "didakwa.", "raswah.": "rasuah.",
       "seback.": "sebeg.", "Comment": "Komen", "keluar": "ke luar", "lagi,": "lagi?", "pangkalan": "Pangkalan",
       "udara": "Udara", "5000": "5,000", "Lapan": "Lapan", "mahkamah,": "mahkamah.", "kilo": "kilo", "besar,": "besar.",
       "17": "17", "Kira-kira": "Kira-kira"}
KEY = {"politik", "lari", "96", "21", "penerbangan.", "ke Labuan", "Tawau,", "Indonesia", "Filipina.", "Tiga", "Emas.",
       "5,000", "dalang.", "Sabah", "suami", "isteri", "diburu", "belum", "didakwa.", "26", "9", "Lapan", "dituduh",
       "SPRM", "rasuah.", "dibuang", "kerja,", "Berbaloi", "ke?", "syabu"}

words = []
for i, w in enumerate(W):
    o = w["text"]; t = FIX.get(o, o)
    if o == "3": t = "Tiga" if i + 1 < len(W) and W[i + 1]["text"] == "emas." else "tiga"
    if o == "polis" and i + 1 < len(W) and W[i + 1]["text"] == "negara": t = "Polis"
    if o == "negara" and i and W[i - 1]["text"] == "polis": t = "Negara"
    elif o == "negara": t = "negara"
    if words and re.search(r"[.?]$", words[-1]["t"]) and t[:1].islower(): t = t[0].upper() + t[1:]
    words.append({"t": t, "o": o, "s": round(w["start"], 3), "e": round(w["end"], 3)})
# "ahli politik" in the hook and both later mentions, and "tiga dalang" read as key phrases
for k, w in enumerate(words):
    if w["o"] == "ahli" and k + 1 < len(words) and words[k + 1]["o"] == "politik": w["key"] = 1
    if w["t"] == "tiga" and k + 1 < len(words) and words[k + 1]["o"] == "dalang.": w["key"] = 1

def key(w): return 1 if (w.get("key") or w["t"] in KEY) else 0

# group: split at sentence ends, then commas, max ~26 chars per group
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
WEAK = {"di", "ke", "dan", "yang", "dari", "untuk", "satu", "ada", "tak", "salah", "ahli", "Segi", "sebelum", "masih", "boleh", "selepas", "Pangkalan", "Polis"}
for k in range(len(groups) - 1):
    while groups[k] and groups[k][-1]["t"] in WEAK and len(groups[k]) > 1:
        groups[k + 1].insert(0, groups[k].pop())
k = 1
txt = lambda g: " ".join(x["t"] for x in g)
while k < len(groups):
    if (len(groups[k]) == 1 or len(txt(groups[k])) <= 8) and len(txt(groups[k - 1] + groups[k])) <= (44 if groups[k][-1]["t"].endswith(".") else 30):
        groups[k - 1] += groups.pop(k)
    else:
        k += 1

caps = []
for k, g in enumerate(groups):
    a = g[0]["s"] - 0.08
    b = groups[k + 1][0]["s"] - 0.08 if k + 1 < len(groups) else g[-1]["e"] + 1.2
    caps.append({"a": round(a, 3), "b": round(b, 3), "w": [{"t": w["t"], "at": w["s"], "k": key(w)} for w in g]})

def at(orig, n=1):
    c = 0
    for w in words:
        if w["o"].lower().strip(".,?:") == orig.lower().strip(".,?:"):
            c += 1
            if c == n: return w["s"]
    raise SystemExit(f"word not found: {orig} #{n}")

T = {
  "kes": at("Kes"), "dalang": at("dalangnya"), "ahli1": at("ahli"), "politik1": at("politik"), "lari1": at("lari"),
  "ingat": at("Ingat"), "nov": at("November"), "k96": at("96"), "subang": at("Subang"), "harini": at("Hari"),
  "ketua": at("ketua"), "aktif": at("aktif"), "k2024": at("2024"), "kira": at("Kira-kira"), "k21": at("21"),
  "penerbangan": at("penerbangan"), "dari": at("Dari"), "labuan": at("kelabuan"), "tawau": at("tawau"),
  "indonesia": at("Indonesia"), "filipina": at("Filipina"), "bekalan": at("Bekalan"), "segi": at("segi"),
  "upah": at("Upahnya"), "lima1": at("5000"), "k90": at("90"), "tiga": at("3", 2), "politik2": at("politik", 2),
  "suami": at("suami"), "isteri": at("istri"), "penyelaras": at("penyelaras"), "politik3": at("politik", 3),
  "lari2": at("lari", 2), "luar2": at("keluar", 2), "ketiga": at("Ketiga-tiga"), "diburu": at("diburu"), "belum": at("belum"),
  "setakat": at("Setakat"), "k26": at("26"), "sembilan": at("9"), "lapan": at("Lapan"), "sprm": at("SPRM"),
  "rasuah": at("raswah"), "panglima": at("Panglima"), "buang": at("dibuang"), "lima2": at("5000", 2),
  "berbaloi": at("Berbaloi"), "komen": at("Comment"),
}
END_VO = words[-1]["e"]
T["end_vo"] = END_VO
DUR = round(END_VO + 3.2, 2)

js = "// generated by tools/build_story.py — do not edit by hand\n"
js += f"export const DURATION = {DUR};\n"
js += "export const T = " + json.dumps(T) + ";\n"
js += "export const CAPS = " + json.dumps(caps, ensure_ascii=False) + ";\n"
open(os.path.join(ROOT, "assets", "story.js"), "w").write(js)
for c in caps: print(f'{c["a"]:6.2f}-{c["b"]:6.2f}  ' + " ".join(("*" if w["k"] else "") + w["t"] for w in c["w"]))
print("DURATION", DUR, "END_VO", END_VO)
