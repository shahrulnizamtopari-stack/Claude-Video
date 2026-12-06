#!/usr/bin/env python3
"""Storyboard stand-in: estimated word timings from SCRIPT text (no VO yet) -> assets/transcript.json.
Replace with a real transcription once the voiceover arrives."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TXT = ("ECRL mula bergerak 12 Disember ni. Tapi sebelum korang naik, kena tahu… projek ni penuh drama politik. Siapa punya idea? "
       "Tahun 2016, kerajaan Najib tandatangan dengan syarikat China, CCCC. Harga masa tu, 55 bilion ringgit. 85 peratus dibiayai pinjaman bank China. "
       "2018, kerajaan bertukar. Lim Guan Eng kata kos sebenar, termasuk kos pembiayaan, 81 bilion. Projek digantung. Mahathir runding semula. "
       "Kos binaan turun ke 44 bilion, laluan dialih ke selatan. Tapi 2020, kerajaan bertukar lagi. Laluan dipusing balik ke utara, kos binaan naik ke 50 bilion. "
       "Selangor bantah, katanya kawasan tadahan air terancam. Dan bab paling panas… di mahkamah, bekas pembantu Najib mendakwa ECRL pernah dicadangkan kepada China "
       "sebagai sebahagian rancangan selamatkan 1MDB. Najib nafikan, dan dakwaan ni tak pernah dibuktikan. Hari ni, kos penuh ECRL hampir 75 bilion. "
       "Tambang Gombak ke Kota Bharu, 125 ringgit. Unjuran hasil penumpang tahun pertama? Sekitar 190 juta je. 5 Perdana Menteri, 1 landasan. "
       "Jadi ECRL ni pelaburan masa depan… atau beban yang kita warisi? Siapa paling patut dipersalahkan, atau dipuji? Tulis kat komen.")
SP = {"ECRL": "e c r l", "12": "dua belas", "2016": "dua ribu enam belas", "CCCC": "c c c c", "55": "lima puluh lima", "85": "lapan puluh lima", "2018": "dua ribu lapan belas",
      "81": "lapan puluh satu", "44": "empat puluh empat", "2020": "dua ribu dua puluh", "50": "lima puluh", "1MDB": "satu m d b", "75": "tujuh puluh lima",
      "125": "seratus dua puluh lima", "190": "seratus sembilan puluh", "5": "lima", "1": "satu"}
t, W = 0.15, []
for tok in TXT.split():
    core = re.sub(r"[.,?!…]+$", "", tok); sp = SP.get(core, core)
    d = max(0.15, 0.05 * len(sp) + 0.03); W.append({"text": tok, "start": round(t, 3), "end": round(t + d, 3)}); t += d + 0.02
    if tok.endswith(("…",)): t += 0.35
    elif tok.endswith((".", "?", "!")): t += 0.28
    elif tok.endswith(","): t += 0.1
json.dump({"words": W, "duration": round(t, 2)}, open(os.path.join(ROOT, "assets", "transcript.json"), "w"), ensure_ascii=False)
print(len(W), "words, est", round(t, 1), "s")
