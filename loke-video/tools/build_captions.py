#!/usr/bin/env python3
"""Builds compositions/captions.html: tidy phrase subtitles (2-4 words), key words in yellow.

Until a voiceover exists, words are spread inside each segment by syllable-ish weight (canonical timing).
When assets/transcript.json exists ([{text,start,end}, ...] matching the script word for word) its times are used.
"""
import json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUR = json.load(open(os.path.join(ROOT, "assets", "timing.json")))["END"] if os.path.exists(os.path.join(ROOT, "assets", "timing.json")) else 81.9
SEGMENTS = [
 (0.1, 2.0, "Bayangkan korang hantar surat resign."),
 (2.1, 6.4, "Bos tak terima. Lepas tu… Raja sendiri panggil, suruh masuk kerja balik."),
 (6.5, 9.9, "Ha, benda ni betul-betul jadi. Kat Anthony Loke."),
 (10.0, 19.6, "Recap kejap. September lepas, Najib dapat tahanan rumah. Loke terus hantar surat letak jawatan. Kata dia, keputusan tu boleh hantar mesej salah kat generasi akan datang."),
 (19.9, 25.1, "Awal November, denda RM50 juta Najib dah dibayar. Najib balik rumah. Loke pun keluar."),
 (25.3, 31.8, "Tapi plot twist. Anwar tak terima pun surat tu. Loke disuruh cuti. Kementerian, PM jaga sendiri."),
 (32.4, 38.8, "Dua Disember. Loke dipanggil ke Istana. Agong titah: sambung tugas. Banyak lagi kerja tak siap."),
 (39.0, 49.8, "DAP pun bermesyuarat. Keputusan: Loke balik. Tapi dengan satu syarat dari dia sendiri. Gaji dan elaun menteri, semua diderma untuk pendidikan. Sampai habis penggal."),
 (50.1, 54.3, "Lapan Disember, lepas sebulan cuti, Loke masuk ofis kat Putrajaya."),
 (54.5, 62.8, 'Soalan semua orang: menyesal tak? Jawapan dia: "Tak ada penyesalan." Dia tahu akan kena kritik. Kata dia, apa pun keputusan, tetap kena kritik.'),
 (63.1, 75.9, "So ada dua cara nak tengok benda ni. Satu: ni prinsip. Gaji menteri diderma, dan DAP kata pendirian dia pasal tahanan rumah Najib tak berubah. Dua: ni U-turn. Dah letak jawatan, balik jugak."),
 (76.1, 80.3, 'Kalau korang jadi Loke, korang balik ke tak? Komen "BALIK" atau "TAK".'),
]
KEY = {"resign", "raja", "loke", "anthony", "tahanan", "rm50", "juta", "dibayar", "keluar", "plot", "twist", "cuti",
       "istana", "agong", "sambung", "tugas", "pendidikan", "diderma", "penggal", "putrajaya", "penyesalan", "kritik",
       "prinsip", "uturn"}
MAXW, MAXC = 4, 24

def norm(w): return re.sub(r"[^\w]", "", w.lower())
def endc(w): return w.rstrip('"”')[-1]
def weight(w): return max(2, len(re.sub(r"\W", "", w))) + (3 if re.search(r"\d", w) else 0) + (2 if endc(w) in ".?:,…" else 0)

words = []
for s, e, text in SEGMENTS:
    ws = text.split(); tot = sum(weight(w) for w in ws); t = s
    for w in ws:
        d = (e - s) * weight(w) / tot; words.append({"text": w, "start": round(t, 3), "end": round(t + d, 3)}); t += d
tp = os.path.join(ROOT, "assets", "transcript.json")
if os.path.exists(tp):
    tr = json.load(open(tp)); assert len(tr) == len(words), (len(tr), len(words))
    for w, x in zip(words, tr): w["start"], w["end"] = x["start"], x["end"]

groups, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    nxt = words[i + 1] if i + 1 < len(words) else None
    brk = nxt is None or endc(w["text"]) in ".?:…" or len(cur) >= MAXW or nxt["start"] - w["end"] > 0.3 \
        or len(" ".join(x["text"] for x in cur)) + 1 + len(nxt["text"]) > MAXC or (endc(w["text"]) == "," and len(cur) >= 2)
    if brk: groups.append(cur); cur = []

# never leave one word alone at a sentence end: pull it back into the group before it when that still fits
for i in range(len(groups) - 1, 0, -1):
    g = groups[i]
    if len(g) == 1 and len(" ".join(x["text"] for x in groups[i - 1] + g)) <= 26 and endc(groups[i - 1][-1]["text"]) not in ".?:…":
        groups[i - 1] += g; del groups[i]
    elif len(g) == 1 and len(groups[i - 1]) >= 3 and endc(groups[i - 1][-1]["text"]) not in ".?:…":
        g.insert(0, groups[i - 1].pop())
def fs(g):  # long phrases shrink so the pill stays inside 900 px (about 35 px per character at 62 px)
    n = len(" ".join(x["text"] for x in g)); return "" if n <= 24 else f' style="font-size:{62 * 24 / n:.0f}px"'
rows, js = [], []
for i, g in enumerate(groups):
    s = max(0.12, g[0]["start"] - 0.05)
    e = min(groups[i + 1][0]["start"] - 0.05 if i + 1 < len(groups) else DUR - 0.05, g[-1]["end"] + 0.35)
    spans = " ".join(f'<span class="w{" key" if norm(w["text"]) in KEY or re.fullmatch(r'"?[A-Z]{3,}"?[.,]?', w["text"]) else ""}">{html.escape(w["text"])}</span>' for w in g)
    rows.append(f'    <div id="cg{i}" class="clip cap" data-start="{s:.2f}" data-duration="{e - s:.2f}" data-track-index="1"><div class="pill" id="cp{i}"{fs(g)}>{spans}</div></div>')
    js.append(f"[{i},{s:.2f},{e:.2f}]")

out = f'''<template>
  <style>
    @font-face {{ font-family: "Montserrat"; font-weight: 800; src: url("assets/fonts/montserrat-latin-800-normal.woff2") format("woff2"); }}
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    #root .cap {{ position: absolute; left: 0; right: 0; top: 1176px; height: 130px; display: flex; align-items: center; justify-content: center; }}
    #root .pill {{ display: inline-block; white-space: nowrap; padding: 20px 34px 22px; border-radius: 22px; background: rgba(8,11,20,.88);
      box-shadow: 0 10px 30px rgba(0,0,0,.45); font-family: "Montserrat", sans-serif; font-weight: 800; font-size: 62px; line-height: 1; letter-spacing: -0.5px; color: #fff; }}
    #root .w.key {{ color: #ffc531; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920" data-layout-allow-overflow>
{chr(10).join(rows)}
  </div>
  <script>
    (function () {{
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      [{",".join(js)}].forEach(([i, s, e]) => {{
        const p = "#cp" + i;
        tl.fromTo(p, {{ opacity: 0, y: 14, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.14, ease: "power2.out" }}, s);
        tl.to(p, {{ opacity: 0, duration: 0.1, ease: "power2.in" }}, e - 0.1);
        tl.set(p, {{ opacity: 0, visibility: "hidden" }}, e);
      }});
      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
'''
open(os.path.join(ROOT, "compositions", "captions.html"), "w").write(out)
json.dump(words, open(os.path.join(ROOT, "assets", "words.json"), "w"), ensure_ascii=False)
print(len(words), "words,", len(groups), "groups;", " | ".join(" ".join(w["text"] for w in g) for g in groups))
