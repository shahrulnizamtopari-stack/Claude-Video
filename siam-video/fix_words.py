"""fix_words.py - word times on the ORIGINAL voice from phrase anchors read off its pauses (the auto DP drifted).
Each phrase's words are spread by syllables between its start and end. tighten.py remaps them."""
import re
from align import syl
A = [("Thailand satu-satunya negara Asia Tenggara yang tak pernah dijajah", 0.13, 3.65),
     ("Tapi untuk kekal bebas", 4.12, 5.33), ("Siam lepaskan tanah hampir seluas Malaysia", 5.66, 8.11),
     ("Dan sebahagian tanah tu", 8.56, 9.64), ("sekarang dalam Malaysia", 9.87, 10.79),
     ("Lapan belas sembilan puluh tiga", 11.20, 12.77),
     ("Dua kapal perang Perancis rempuh muara Chao Phraya", 13.34, 16.30), ("dan halakan meriam ke Bangkok", 16.60, 18.16),
     ("Raja Chulalongkorn", 18.76, 19.78), ("tak ada pilihan", 19.84, 20.50),
     ("Siam serahkan tebing timur Sungai Mekong", 20.91, 23.23), ("Hari ni", 23.51, 23.95), ("itulah Laos", 24.26, 25.02),
     ("Tiga tahun kemudian", 25.49, 26.45), ("British dan Perancis berjanji", 26.60, 28.26),
     ("Lembah Chao Phraya", 28.74, 29.71), ("tak boleh disentuh", 29.77, 30.70),
     ("Siam jadi penampan antara dua empayar", 31.12, 33.42),
     ("Tapi tanah di pinggir", 33.81, 34.91), ("masih boleh diambil", 35.11, 36.12),
     ("Sembilan belas empat", 36.53, 37.34), ("tebing barat Mekong", 37.65, 38.65),
     ("Sembilan belas tujuh", 38.99, 39.80), ("Battambang dan Siem Reap", 40.01, 41.33),
     ("tempat Angkor Wat berdiri", 41.69, 43.01),
     ("Sembilan belas sembilan", 43.40, 44.33), ("giliran British", 44.52, 45.49),
     ("Kedah", 45.76, 46.16), ("Perlis", 46.37, 46.89), ("Kelantan dan Terengganu diserahkan", 47.04, 48.79),
     ("Sebagai ganti", 49.16, 49.87), ("Siam dapat pinjaman untuk bina landasan kereta api", 50.12, 53.01),
     ("Patani kekal dalam Siam", 53.46, 54.86),
     ("Lebih tiga ratus ribu kilometer persegi terlepas", 55.23, 58.18),
     ("Tapi Bangkok tak pernah jatuh", 58.53, 60.06),
     ("Dan kalau bukan sebab perjanjian tu", 60.46, 62.25),
     ("Kedah dan Kelantan mungkin masih dalam Thailand hari ni", 62.58, 65.48)]

def build():
    out = []
    for ph, s, e in A:
        ws = re.findall(r"[A-Za-z'-]+", ph); ss = [syl(w) for w in ws]; tot = sum(ss); t = s
        for w, k in zip(ws, ss):
            d = (e - s) * k / tot
            out.append(dict(w=w, s=round(t, 3), e=round(t + d * 0.95, 3))); t += d
    return out
