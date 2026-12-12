"""subs.py - subtitle layer (separate from the clean render): subs.ass, words highlighted as they are spoken.
usage: python3 subs.py preview|final  -> burns subs onto <name>_clean.mp4 -> <name>.mp4"""
import json, os, sys, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
NUMS = [("sembilan puluh tujuh peratus", "97%"), ("lapan belas empat puluh satu", "1841"),
        ("lapan belas empat puluh enam", "1846"), ("lapan belas tujuh puluh tujuh", "1877"),
        ("lapan belas sembilan puluh", "1890"), ("sembilan belas dua puluh sembilan", "1929")]
BREAK_AFTER = {"dia", "tu", "malaysia", "dulu", "borneo", "luzon", "datang", "brooke", "sarawak", "upahnya", "sendiri",
               "british", "eropah", "mara", "sungai", "limbang", "dua", "darat", "peta", "seria", "ditubuhkan",
               "sertai", "asia"}

def tokens():
    W = json.load(open(os.path.join(HERE, "words.json")))
    out = []; i = 0
    while i < len(W):
        hit = None
        for words, txt in NUMS:
            ws_ = words.split()
            if [w["w"].lower() for w in W[i:i + len(ws_)]] == ws_:
                hit = (txt, len(ws_)); break
        if hit:
            out.append(dict(w=hit[0], s=W[i]["s"], e=W[i + hit[1] - 1]["e"], raw=W[i + hit[1] - 1]["w"].lower(), n=hit[1])); i += hit[1]
        else:
            out.append(dict(w=W[i]["w"], s=W[i]["s"], e=W[i]["e"], raw=W[i]["w"].lower())); i += 1
    return out

GOLDW = {"97%", "brunei", "1841", "1846", "1877", "1890", "1929", "minyak", "terkaya", "upahnya?"}
REDW = {"malaysia", "sarawak", "sabah", "labuan", "limbang", "hilang", "british", "inggeris", "brooke", "terbelah"}

def _punct():
    import re, align
    toks = re.findall(r"([A-Za-z']+)([.,?]?)", align.SCRIPT)
    return [p for _, p in toks]

def chunks(tk, maxw=5, maxc=30):
    # punctuation from the script decides breaks and capitals
    P = _punct(); raw = json.load(open(os.path.join(HERE, "words.json")))
    ends = []; k = 0
    for t in tk:
        k += t.get("n", 1)
        ends.append(P[k - 1] if k - 1 < len(P) else "")
    res = []; cur = []
    for i, t in enumerate(tk):
        t = dict(t); t["p"] = ends[i]
        if cur and (len(cur) >= maxw or len(" ".join(x["w"] for x in cur + [t])) > maxc):
            res.append(cur); cur = []
        cur.append(t)
        if t["p"] and t["p"] in ".?,":
            res.append(cur); cur = []
    if cur: res.append(cur)
    merged = []
    for c in res:
        if merged and len(c) == 1 and merged[-1][-1]["p"] not in (".", "?") and len(" ".join(x["w"] for x in merged[-1] + c)) <= 37:
            merged[-1] = merged[-1] + c
        else:
            merged.append(c)
    # capitals only at sentence starts
    prev = "."
    for c in merged:
        for x in c:
            if prev in (".", "?") and x["w"][0].isalpha(): x["w"] = x["w"][0].upper() + x["w"][1:]
            elif x["w"] not in ("Brunei", "Malaysia", "Borneo", "Sulu", "Luzon", "Inggeris", "James", "Brooke", "Sarawak", "Labuan",
                                "British", "Sabah", "Eropah", "Charles", "Limbang", "Seria", "Asia") and x["w"][0].isalpha():
                x["w"] = x["w"][0].lower() + x["w"][1:]
            prev = x["p"]
    return merged

def colour(w):
    k = w.lower()
    if k in GOLDW or k[:4].isdigit(): return "&H3FD2FF&"     # gold (BGR)
    if k in REDW: return "&H4A5AFF&"                      # red
    return "&HFFFFFF&"

def ts(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def build(W=360, H=640):
    fs = int(H * 0.031); mv = int(H * 0.29)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter Medium,{fs},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0.4,0,1,0,0,2,44,64,{mv},1
Style: Halo,Inter Medium,{fs},&HFF000000,&HFF000000,&H50000000,&HFF000000,0,0,0,0,100,100,0.4,0,1,{max(3, fs // 4)},0,2,44,64,{mv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    ch = chunks(tokens(), maxw=5, maxc=30)
    for ci, c in enumerate(ch):
        c_end = ch[ci + 1][0]["s"] if ci + 1 < len(ch) and ch[ci + 1][0]["s"] - c[-1]["e"] < 0.6 else c[-1]["e"] + 0.25
        plain = []
        for j, x in enumerate(c):
            wd = x["w"]
            plain.append(wd)
        for k, w in enumerate(c):
            t0 = w["s"]; t1 = c[k + 1]["s"] if k + 1 < len(c) else c_end
            fad = r"{\fad(140,0)}" if k == 0 else ""
            txt = " ".join((r"{\c&H8AD6F2&}" + p + r"{\c&HFFFFFF&}") if j == k else p for j, p in enumerate(plain))
            lines.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Halo,,0,0,0,,{fad}" + r"{\blur9}" + " ".join(plain))
            lines.append(f"Dialogue: 1,{ts(t0)},{ts(t1)},Sub,,0,0,0,,{fad}{txt}")
    path = os.path.join(HERE, "subs.ass")
    open(path, "w").write(head + "\n".join(lines) + "\n")
    return path

def burn(name, W, H):
    p = build(W, H)
    src = os.path.join(HERE, f"{name}_clean.mp4"); dst = os.path.join(HERE, f"{name}.mp4")
    crf = "23" if name == "preview" else "16"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf", f"ass={p}:fontsdir=/usr/share/fonts/opentype/inter",
                    "-c:v", "libx264", "-preset", "veryfast" if name == "preview" else "slow", "-tune", "film", "-crf", crf, "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", dst], check=True)
    print("wrote", dst)

if __name__ == "__main__":
    name = sys.argv[1]
    burn(name, *((360, 640) if name == "preview" else (1080, 1920)))
