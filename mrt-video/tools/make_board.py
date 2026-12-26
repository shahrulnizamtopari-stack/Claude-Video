#!/usr/bin/env python3
"""python3 tools/make_board.py : boards/storyboard-page.html, boards/storyboard.jpg and STORYBOARD.md from boards/stills. Times come from the voiceover with its long gaps trimmed."""
import base64, html, io, os, re, subprocess, sys
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ST = os.path.join(R, "boards", "stills"); V = os.path.join(R, "v1")
# key | voice second where the shot starts | line in plain Malay (subtitles) | picture | sound
B = [
 ("1", 0, "Kau nak bina tren merentas KL.", "Tren MRT atas landasan tinggi menuju bandar raya. KLCC di depan, landasan habis di tengah jalan.", "Tren berdesing, berhenti"),
 ("2", 2.40, "Tapi atas tanah dah penuh. Jalan, bangunan, semua dah ada.", "Jalan Bukit Bintang sesak: kereta, bas, motor, monorel di atas, orang di kaki lima.", "Hon, enjin, motor mencelah"),
 ("3", 7.30, "Jadi kau turun bawah tanah. Sembilan setengah kilometer.", "Seluruh bandar dibelah. Dua garisan terowong melintas bawah tanah dari kiri ke kanan.", "Tanah terbelah, garisan meluncur"),
 ("4", 10.93, "Tapi bawah KL tu batu kapur. Penuh gua, penuh air.", "Kamera turun ke batu kapur. Gua besar kecil, stalaktit, air bawah tanah.", "Titisan air, gema gua"),
 ("5", 15.68, "Mesin biasa masuk, lumpur dia hilang ke dalam gua.", "Mesin korek tembus dinding gua. Lumpur cair tumpah keluar dan masuk dalam air.", "Batu pecah, lumpur mencurah"),
 ("6a", 19.26, "Jadi kau guna mesin yang direka khas untuk tanah KL.", "Kepala mesin besar dengan mata pemotong merah, pekerja berdiri di sebelah.", "Motor berat mula berpusing"),
 ("6b", 22.60, "Lumpur dia lagi pekat.", "Lumpur pekat penuhkan gua. Mesin lalu di tengah, gua tak runtuh.", "Lumpur pekat bergerak, geram mesin"),
 ("7a", 24.55, "Tapi sampai Bukit Bintang, lumpur tu tertolak naik.", "Lumpur naik ikut rekahan dari terowong sampai keluar atas jalan.", "Tekanan naik, lumpur menyembur"),
 ("7b", 27.64, "Jalan berlubang.", "Jalan runtuh jadi lubang besar. Penghadang dipasang, tiada sesiapa di dalam.", "Asfalt patah, runtuh"),
 ("8a", 28.98, "Jadi kau tampal dengan simen.", "Lori pam hulur belalai atas lubang, simen naik memenuhi lubang.", "Pam simen, simen mencurah"),
 ("8b", 30.73, "Lepas tu kau pantau bangunan, setiap empat jam.", "Juruukur meneropong alat ukur. Cermin pengesan kecil melekat di dinding bangunan.", "Alat ukur berbunyi bip"),
 ("9", 34.01, "Tapi Bukit Bintang sempit. Mana nak letak dua landasan?", "Jalan dibelah melintang. Dua terowong sebelah-menyebelah tersepit antara tiang bawah bangunan, tak muat.", "Dua dentum kiri dan kanan, bunyi salah"),
 ("10", 37.97, "Jadi kau susun. Satu atas, satu bawah.", "Stesen Bukit Bintang dibelah: dinding merah, dua platform bertingkat, tren di setiap satu.", "Dum atas, dum bawah, pintu tren"),
 ("11", 41.59, "Sampai TRX, kau dah empat puluh empat meter bawah tanah.", "Kamera turun tingkat demi tingkat di stesen TRX sampai ke dasar.", "Setiap tingkat satu ketukan"),
 ("12", 45.17, "Lepas Maluri, tren keluar balik ke atas.", "Tren keluar dari mulut terowong, naik ke cahaya matahari.", "Angin terowong, tren meluru"),
 ("13a", 48.18, "Hari ni, atas sana jem.", "Jalan Bukit Bintang hari ini, kereta tak bergerak.", "Hon, enjin melahu"),
 ("13b", 50.16, "Bawah ni, tren jalan terus.", "Kamera terus menjunam bawah jalan yang sama. Tren meluncur laju.", "Senyap sekejap, tren lalu laju"),
 ("14", 52.46, "Kau baru je bina MRT bawah KL.", "Semuanya siap dalam satu gambar: KLCC, jalan sesak, dua tren bertindih, gua di bawah.", "Semua bunyi bercantum"),
 ("15", 55.05, "Tak.", "Hitam putih. Terowong kosong, kaku.", "Satu ketukan, lepas tu senyap"),
 ("16", 55.95, "Pekerja bawah tanah yang bina.", "Ratusan pekerja berdiri depan mesin yang baru tembus dinding. Tahan dua saat, habis.", "Tapak kaki ramai, berhenti serentak"),
]
P = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), (-[\d.]+)\]", subprocess.run([sys.executable, os.path.join(V, "tools/trim_gaps.py"), os.path.join(V, "assets/voiceover.wav"), "0.20", "33.22:0.35,51.71:0.35,54.30:0.45,55.23:0.45"], capture_output=True, text=True).stdout)]
tm = lambda x: x + sum(d for a, d in P if a < x) - (.08 if x else 0)
S0 = [tm(b[1]) for b in B]; END = tm(57.3) + 2; T = list(zip(S0, S0[1:] + [END])); N = len(B)
fmt = lambda x: f"{int(x // 60)}:{x % 60:04.1f}"; im = lambda k: Image.open(os.path.join(ST, k + ".jpg")).convert("RGB")
def b64(m, w, q=80): m = m.resize((w, m.height * w // m.width), Image.LANCZOS); b = io.BytesIO(); m.save(b, "JPEG", quality=q); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
def beat(v): m = re.match(r"(Tapi|Jadi)\b(.*)", v); return f'<b class="{m[1].lower()}">{m[1]}</b>{html.escape(m[2])}' if m else html.escape(v)
cards = "".join(f'<li><img src="{b64(im(k), 420)}" alt="Syot {k}: {html.escape(s)}" loading="lazy"><div><small>Syot {k}, {fmt(a)} hingga {fmt(b)}</small><h3>{beat(v)}</h3><p>{s}</p><p class="s">Bunyi: {f}</p></div></li>' for (k, _, v, s, f), (a, b) in zip(B, T))
h = im("14"); pg = open(os.path.join(R, "tools", "board_template.html")).read().replace("{{CARDS}}", cards).replace("{{HERO}}", b64(h, 1000)).replace("{{DUR}}", str(round(END))).replace("{{N}}", str(N))
open(os.path.join(R, "boards", "storyboard-page.html"), "w").write(pg)
w, hh, c = 300, 533, 5; S = Image.new("RGB", (c * w, -(-N // c) * hh), "#111417"); D = ImageDraw.Draw(S)
for i, b in enumerate(B): x, y = i % c * w, i // c * hh; S.paste(im(b[0]).resize((w, hh), Image.LANCZOS), (x, y)); D.rectangle((x + 8, y + 8, x + 52, y + 36), fill="#15181d"); D.text((x + 14, y + 11), b[0], fill="white", font_size=19)
S.save(os.path.join(R, "boards", "storyboard.jpg"), quality=86)
md = f"# MRT bawah KL: storyboard\n\nStatus: tunggu kelulusan. {END:.1f} s ikut VO sebenar (gap dirapatkan), 1080x1920, 30 fps, {N} syot.\nKod syot: `v1/assets/film.js`. Bina semula: `cd v1 && node tools/stills.cjs ../boards/stills 1080 1920 1 2 3:2.6` (syot:saat), kemudian `python3 tools/make_board.py`.\nVO loghat Terengganu, sari kata Bahasa Melayu biasa.\n\n| Syot | Masa | Sari kata | Gambar | Bunyi |\n|---|---|---|---|---|\n"
md += "".join(f"| {k} | {fmt(a)}-{fmt(b)} | {v} | {s} | {f} |\n" for (k, _, v, s, f), (a, b) in zip(B, T))
md += "\n## Sebenar\n- Bangunan, jalan, monorel, jajaran terowong, stesen dan mulut terowong Maluri ikut kedudukan dalam OpenStreetMap.\n- Syot 9 guna tempat di Jalan Bukit Bintang yang jarak bangunan ke bangunan cuma kira-kira 17 m dalam peta.\n- 9.5 km, batu kapur, lumpur naik ke jalan, tampalan simen, pantauan setiap 4 jam, platform bertingkat dan 44 m di TRX: sumber dalam `SCRIPT.md`.\n\n## Ilustrasi\n- Bentuk gua, lapisan tanah, tiang bawah bangunan, bahagian dalam mesin, susun atur stesen dan muka bangunan.\n- Rekahan lumpur dilukis lebih jelas daripada keadaan sebenar. Lokasi lubang dalam gambar bukan lokasi tepat kejadian.\n- Syot 13b: jarak jalan ke terowong dipermudahkan.\n\n## Masih kena buat masa build\n- Tambah butiran kereta dan muka orang untuk syot dekat (2, 8b, 13a).\n- Syot panjang (2, 3, 4, 9) perlu gerakan kedua di tengah.\n- Kredit OpenStreetMap di hujung video.\n"
open(os.path.join(R, "STORYBOARD.md"), "w").write(md); print("dur", round(END, 1), [(b[0], round(y - x, 2)) for b, (x, y) in zip(B, T)], os.path.getsize(os.path.join(R, "boards", "storyboard-page.html")) // 1024, "KB")
