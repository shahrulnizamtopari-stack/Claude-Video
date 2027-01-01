#!/usr/bin/env python3
"""python3 tools/make_board.py : boards/storyboard-page.html, boards/storyboard.jpg and STORYBOARD.md from boards/stills. Times are estimates until the voiceover arrives."""
import base64, html, io, json, os, re, subprocess, sys
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ST = os.path.join(R, "boards", "stills"); V = os.path.join(R, "v1")
# picture | sound, one per shot; cut times and subtitle lines come from v1/assets/timing.js
Q = [
 ("Rapat pada tangan gondola. Kabel lari di bawahnya, tangan mengatup, kamera undur nampak gondola. Tajuk.", "Kabel berdesing, klik besi"),
 ("Gunung tinggi, hutan tebal, kabus di kaki.", "Angin gunung, cengkerik hutan"),
 ("Garis jingga naik dari kaki gunung sampai puncak.", "Siulan naik"),
 ("Tiang naik satu-satu ikut garis, kiraan sampai 22.", "22 dentum pendek, makin tinggi"),
 ("Terus dari atas. Kawasan lapang kecil di tengah hutan.", "Burung, angin daun"),
 ("Helikopter terbang atas hutan, sebatang tiang tergantung.", "Kipas helikopter"),
 ("Dari tanah. Pekerja tunggu, tiang turun di atas kepala.", "Kipas helikopter dekat, angin, isyarat wisel"),
 ("Lereng dipotong. Tanah menggelongsor, tiang senget.", "Tanah menggelongsor, besi mengerang"),
 ("Empat kaki konkrit turun ke dalam tanah, tiang tegak semula.", "Korek, konkrit masuk"),
 ("Kamera turun ikut kaki, sampai masuk batu granit.", "Gerudi kena batu, hentak"),
 ("Atas tiang. Tali kecil menarik kabel besar lalu atas roda.", "Roda berpusing, tali tegang"),
 ("Dalam stesen. Dua hujung kabel dianyam jadi satu.", "Dawai bergeser, ketuk"),
 ("Kabel menyala jingga, nampak satu gelung sampai ke atas.", "Dengung keliling"),
 ("Gondola lalu tiang. Anak panah ke atas dan ke depan.", "Roda tiang berderap"),
 ("Bawah roda besar di stesen. Roda tak berhenti.", "Motor, dengung berat"),
 ("Gondola laju lalu, kiraan naik sampai 6 m/s.", "Angin laju"),
 ("Dari belakang penumpang. Mereka menunggu di stesen.", "Stesen riuh perlahan"),
 ("Tangan nampak jelas. Label Tangan dan Spring.", "Besi berbunyi, spring"),
 ("Gondola masuk stesen, tangan terbuka, kabel terlepas.", "Klak, tangan buka"),
 ("Rapat. Tangan kosong, kabel terus lari di bawahnya.", "Kabel berdesing seorang diri"),
 ("Gondola bergerak perlahan di bawah barisan tayar.", "Tayar berdecit perlahan"),
 ("Orang melangkah masuk, pintu menutup.", "Tapak kaki, pintu menutup"),
 ("Gondola perlahan, kabel atas dia laju. Dua anak panah.", "Dua bunyi, satu laju satu perlahan"),
 ("Apa jadi kalau genggam terus. Gondola terhuyung.", "Sentapan kuat, kaca bergegar"),
 ("Tayar memusing makin laju, gondola dipecut.", "Tayar memecut, nada naik"),
 ("Tangan dan kabel sebelah menyebelah, sama laju.", "Dua bunyi jadi satu nada"),
 ("Rapat. Tangan mengatup pada kabel.", "Klik kuat"),
 ("Gondola keluar atas gaung, kabus di bawah.", "Senyap, angin tinggi"),
 ("Rapat pada spring. Semua bunyi motor mati, tangan tetap genggam.", "Elektrik mati, tinggal angin"),
 ("Petang. Seluruh laluan sampai ke puncak.", "Kabel lembut, angin"),
 ("Hitam putih. Gunung kosong, tiada tiang, tiada kabel.", "Semua bunyi mati"),
 ("Pekerja berdiri depan tiang. Habis.", "Tapak kaki ramai, angin"),
]
C, SB, END = json.loads(subprocess.run(["node", "--input-type=module", "-e", f'import("file://{V}/assets/timing.js").then((m) => console.log(JSON.stringify([m.CUTS, m.SUBS, m.DUR])))'], capture_output=True, text=True, check=True).stdout)
B = [(k, t, next((x for a, _, x in SB if a >= t - 0.2), ""), *q) for (k, t), q in zip(C, Q)]; assert len(B) == len(Q) == 32
S0 = [b[1] for b in B]; T = list(zip(S0, S0[1:] + [END])); N = len(B)
fmt = lambda x: f"{int(x // 60)}:{x % 60:04.1f}"; im = lambda k: Image.open(os.path.join(ST, k + ".jpg")).convert("RGB")
def b64(m, w, q=80): m = m.resize((w, m.height * w // m.width), Image.LANCZOS); b = io.BytesIO(); m.save(b, "JPEG", quality=q); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
def beat(v): m = re.match(r"(Tapi|Jadi)\b(.*)", v); return f'<b class="{m[1].lower()}">{m[1]}</b>{html.escape(m[2])}' if m else html.escape(v)
cards = "".join(f'<li><img src="{b64(im(k), 420)}" alt="Syot {k}: {html.escape(s)}" loading="lazy"><div><small>Syot {k}, {fmt(a)} hingga {fmt(b)}</small><h3>{beat(v)}</h3><p>{s}</p><p class="s">Bunyi: {f}</p></div></li>' for (k, _, v, s, f), (a, b) in zip(B, T))
h = im("28"); pg = open(os.path.join(R, "tools", "board_template.html")).read().replace("{{CARDS}}", cards).replace("{{HERO}}", b64(h, 1000)).replace("{{DUR}}", str(round(END))).replace("{{N}}", str(N))
open(os.path.join(R, "boards", "storyboard-page.html"), "w").write(pg)
w, hh, c = 300, 533, 8; S = Image.new("RGB", (c * w, -(-N // c) * hh), "#111417"); D = ImageDraw.Draw(S)
for i, b in enumerate(B): x, y = i % c * w, i // c * hh; S.paste(im(b[0]).resize((w, hh), Image.LANCZOS), (x, y)); D.rectangle((x + 8, y + 8, x + 52, y + 36), fill="#15181d"); D.text((x + 14, y + 11), b[0], fill="white", font_size=19)
S.save(os.path.join(R, "boards", "storyboard.jpg"), quality=86)
md = f"# Genting SkyWay: storyboard\n\nStatus: menunggu kelulusan. Anggaran {END:.0f} s (masa sebenar ikut VO), 1080x1920, 30 fps, {N} syot.\nKod syot: `v1/assets/film.js`. Bina semula: `python3 tools/stills.py boards/stills 1080 1920`, kemudian `python3 tools/make_board.py`.\nVO loghat Terengganu, sari kata Bahasa Melayu biasa.\n\n| Syot | Masa | Sari kata | Gambar | Bunyi |\n|---|---|---|---|---|\n"
md += "".join(f"| {k} | {fmt(a)}-{fmt(b)} | {v} | {s} | {f} |\n" for (k, _, v, s, f), (a, b) in zip(B, T))
md += "\n## Sebenar\n- Bentuk gunung: data ketinggian sebenar. Laluan, 14 daripada 22 tiang, jalan dan bangunan: data OpenStreetMap (© OpenStreetMap contributors, ODbL).\n- 22 tiang, paling tinggi 51 m, 6 m/s, helikopter, empat kaki konkrit sampai granit: sumber dalam `SCRIPT.md`.\n\n## Ilustrasi\n- Kedudukan 8 tiang lagi, tinggi setiap tiang, rupa dan warna gondola, rupa stesen, helikopter.\n- Cara tarik kabel (syot 11), cara sambung (12) dan bentuk tangan (1, 18 hingga 20, 26, 27, 29): cara umum kereta kabel jenis ini, bukan lukisan jurutera Genting SkyWay.\n- Syot 8 dan 24 menunjukkan apa jadi kalau salah, bukan kejadian sebenar.\n- Syot 32: pekerja berkumpul ialah gambaran.\n"
open(os.path.join(R, "STORYBOARD.md"), "w").write(md); print("dur", round(END, 1), [(b[0], round(y - x, 2)) for b, (x, y) in zip(B, T)], os.path.getsize(os.path.join(R, "boards", "storyboard-page.html")) // 1024, "KB")
