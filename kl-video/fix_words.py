"""fix_words.py - words.json from phrase anchors read off the pauses of voice_tight.wav (the auto DP slipped at 34-39 s).
Each phrase's words are spread by syllables between its start and end."""
import json, os, re
from align import syl
HERE = os.path.dirname(os.path.abspath(__file__))
A = [("Kuala Lumpur hari ni ada lebih dua juta orang", 0.00, 2.03),
     ("Tapi dia bermula dengan lapan puluh tujuh pelombong", 2.16, 4.35),
     ("Dan dalam masa sebulan", 4.70, 5.82), ("enam puluh sembilan daripada mereka mati", 5.96, 7.68),
     ("Lapan belas lima puluh tujuh", 7.83, 9.11),
     ("Raja Abdullah hantar mereka naik Sungai Klang", 9.26, 11.55), ("cari bijih timah", 11.66, 12.59),
     ("Mereka mendarat di kuala berlumpur", 12.80, 14.49),
     ("tempat Sungai Gombak bertemu Sungai Klang lalu masuk hutan Ampang", 14.64, 18.00),
     ("Hutan tu penuh malaria", 18.20, 19.50), ("Tapi Raja Abdullah hantar seratus lima puluh orang lagi", 19.63, 22.48),
     ("Dua tahun kemudian", 22.63, 23.56), ("timah pertama keluar", 23.71, 24.94),
     ("Peniaga datang", 25.04, 25.98), ("kedai tumbuh dan kuala tu dikenali sebagai Kuala Lumpur", 26.11, 29.52),
     ("Kemudian", 29.66, 30.13), ("perang saudara", 30.26, 31.05), ("Lapan belas tujuh puluh dua", 31.21, 32.63),
     ("Kuala Lumpur ditawan dan dibakar", 32.77, 34.58), ("Yap Ah Loy bina semula", 34.69, 36.29),
     ("Lapan belas lapan puluh", 36.37, 37.61), ("jadi ibu negeri Selangor", 37.69, 39.04),
     ("Setahun kemudian", 39.15, 40.16), ("terbakar lagi", 40.32, 41.15), ("lepas tu banjir", 41.32, 42.35),
     ("British paksa semua bangunan guna batu bata", 42.52, 45.20),
     ("Lapan puluh tujuh orang masuk hutan", 45.29, 47.05), ("Sebulan kemudian", 47.30, 48.23),
     ("cuma lapan belas yang tinggal", 48.43, 49.87), ("Dan dari lumpur tu", 50.05, 51.14),
     ("lahir ibu kota Malaysia", 51.28, 52.87)]
out = []
for txt, s, e in A:
    ws = re.findall(r"[A-Za-z']+", txt); sy = [syl(w) for w in ws]; tot = sum(sy); t = s
    for w, n in zip(ws, sy):
        d = (e - s) * n / tot
        out.append(dict(w=w, s=round(t, 3), e=round(t + d * 0.92, 3))); t += d
json.dump(out, open(os.path.join(HERE, "words.json"), "w"))
print(len(out), "words")
