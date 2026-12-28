#!/usr/bin/env python3
"""python3 tools/make_board.py : boards/storyboard-page.html, boards/storyboard.jpg and STORYBOARD.md from boards/stills. Times come from the voiceover with its long gaps trimmed."""
import base64, html, io, os, re, subprocess, sys
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ST = os.path.join(R, "boards", "stills"); V = os.path.join(R, "v1")
# key | voice second where the shot starts | line in plain Malay (subtitles) | picture | sound
B = [
 ("1", 0, "Kau nak bina landasan kereta api atas laut, dari JB ke Singapura.", "Selat Johor dari udara. Landasan dari JB terputus tengah laut, tiang menunggu. Tajuk di langit.", "Angin tinggi, ombak perlahan"),
 ("2", 4.10, "Kau mula dari sini,", "Hujung landasan belah JB, pekerja di atasnya, kren terapung di sebelah.", "Kren, ombak menampar tiang"),
 ("3", 5.36, "Singapura mula dari sana.", "Pandangan yang sama dari belah Singapura. Bangunan JB nampak di seberang.", "Kren kedua, angin"),
 ("4", 7.03, "Kena jumpa tepat kat tengah.", "Terus dari atas. Dua landasan memanjang, menuju titik yang sama.", "Dua dengung makin rapat"),
 ("5", 9.20, "Tapi tiang tak boleh letak atas dasar laut macam tu je.", "Air dibelah. Tiang diletak atas dasar, tenggelam dalam lumpur dan senget.", "Lumpur menyedut, tiang mengerang"),
 ("6", 12.03, "Jadi kau korek lubang,", "Mesin gerudi berpusing atas pelantar kerja, pekerja memandang.", "Enjin gerudi, besi berpusing"),
 ("7", 13.40, "2 meter lebar, 30 meter dalam.", "Tanah dibelah dari atas laut sampai hujung lubang. Garis ukur 2 m dan 30 m.", "Gerudi makin dalam"),
 ("8", 16.11, "Isi konkrit.", "Empat lubang dibelah. Konkrit naik menelan sangkar besi.", "Konkrit cair naik"),
 ("9", 17.15, "Baru tiang boleh berdiri.", "Tapak duduk atas empat cerucuk, tiang naik di atasnya.", "Acuan naik, hentakan"),
 ("10", 19.15, "Tapi landasan dia berat sangat, tak boleh angkat sekali.", "Kren terapung cuba angkat landasan sebatang. Tali tegang, tongkang senget.", "Tali meregang, enjin meraung"),
 ("11", 22.39, "Jadi kau buat sekeping-sekeping.", "Rapat pada satu keping. Dalamnya kosong, tinggi melebihi orang.", "Besi berlaga, limbungan"),
 ("12", 24.51, "Belah Johor je, 919 keping.", "Kamera naik. Betul-betul 919 keping tersusun atas padang.", "Dentum berat, kren gantri"),
 ("13", 27.55, "Kau gantung,", "Rangka kuning di atas dua tiang, kepingan bergantung berderet.", "Takal, rantai"),
 ("14", 28.53, "cucuk kabel keluli, tarik sampai ketat.", "Keping dibelah. Kabel lalu di dalam, jek kuning menarik, celah rapat.", "Kabel meluncur, jek hidraulik, klik"),
 ("15", 31.52, "Tapi kat Tambak Johor, kereta tak berhenti lalu.", "Tambak Johor sesak dua hala, menara JB di hujung.", "Enjin, hon, motor"),
 ("16", 34.30, "Tak boleh letak penyangga tengah jalan.", "Penyangga merah muncul tengah jalan, dipangkah.", "Dentum, buzz salah"),
 ("17", 36.52, "Jadi kau bina dari satu tiang.", "Satu tiang tepi jalan, keping pertama duduk di atasnya.", "Keping mendarat"),
 ("18", 38.66, "Kiri sekeping, kanan sekeping, macam penimbang.", "Landasan tumbuh kiri dan kanan serentak atas kereta. Label +1 setiap belah.", "Dentum kiri, dentum kanan"),
 ("19", 42.28, "Akhirnya dua negara dah nak jumpa.", "Dari udara, dua hujung landasan makin rapat. Label Malaysia dan Singapura.", "Angin, dengung naik"),
 ("20", 44.50, "Tinggal 17 meter.", "Celah terakhir antara dua tiang. Garis ukur 17.1 m.", "Senyap, angin di celah"),
 ("21", 46.00, "Jadi kau tuang keping yang terakhir. 340 tan.", "Dari atas landasan, paip pam menuang konkrit menutup celah. Label 340 tan.", "Pam konkrit, dentum berat"),
 ("22", 50.03, "Kau baru je bina RTS.", "Tren RTS melintasi sambungan. Label RTS Link.", "Tren lalu"),
 ("23", 51.78, "Tak.", "Hitam putih. Selat kosong, tiada landasan.", "Semua bunyi mati"),
 ("24", 52.43, "Pekerja dari dua belah laut yang bina.", "Pekerja dua belah berkumpul atas sambungan, kamera undur. Habis.", "Tapak kaki ramai, angin laut"),
]
P = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), (-[\d.]+)\]", subprocess.run([sys.executable, os.path.join(V, "tools/trim_gaps.py"), os.path.join(V, "assets/voiceover.wav"), "0.20", "49.47:0.34,51.32:0.38,52.04:0.36"], capture_output=True, text=True).stdout)]
tm = lambda x: x + sum(d for a, d in P if a < x) + (.12 if x else 0)
S0 = [tm(b[1]) for b in B]; END = 47.8; T = list(zip(S0, S0[1:] + [END])); N = len(B)
fmt = lambda x: f"{int(x // 60)}:{x % 60:04.1f}"; im = lambda k: Image.open(os.path.join(ST, k + ".jpg")).convert("RGB")
def b64(m, w, q=80): m = m.resize((w, m.height * w // m.width), Image.LANCZOS); b = io.BytesIO(); m.save(b, "JPEG", quality=q); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
def beat(v): m = re.match(r"(Tapi|Jadi)\b(.*)", v); return f'<b class="{m[1].lower()}">{m[1]}</b>{html.escape(m[2])}' if m else html.escape(v)
cards = "".join(f'<li><img src="{b64(im(k), 420)}" alt="Syot {k}: {html.escape(s)}" loading="lazy"><div><small>Syot {k}, {fmt(a)} hingga {fmt(b)}</small><h3>{beat(v)}</h3><p>{s}</p><p class="s">Bunyi: {f}</p></div></li>' for (k, _, v, s, f), (a, b) in zip(B, T))
h = im("1"); pg = open(os.path.join(R, "tools", "board_template.html")).read().replace("{{CARDS}}", cards).replace("{{HERO}}", b64(h, 1000)).replace("{{DUR}}", str(round(END))).replace("{{N}}", str(N))
open(os.path.join(R, "boards", "storyboard-page.html"), "w").write(pg)
w, hh, c = 300, 533, 6; S = Image.new("RGB", (c * w, -(-N // c) * hh), "#111417"); D = ImageDraw.Draw(S)
for i, b in enumerate(B): x, y = i % c * w, i // c * hh; S.paste(im(b[0]).resize((w, hh), Image.LANCZOS), (x, y)); D.rectangle((x + 8, y + 8, x + 52, y + 36), fill="#15181d"); D.text((x + 14, y + 11), b[0], fill="white", font_size=19)
S.save(os.path.join(R, "boards", "storyboard.jpg"), quality=86)
md = f"# RTS Link: storyboard\n\nStatus: diluluskan, video akhir siap. {END:.1f} s ikut VO sebenar (gap dirapatkan), 1080x1920, 30 fps, {N} syot.\nKod syot: `v1/assets/film.js`. Bina semula: `python3 tools/stills.py boards/stills 1080 1920`, kemudian `python3 tools/make_board.py`.\nVO loghat Terengganu, sari kata Bahasa Melayu biasa.\n\n| Syot | Masa | Sari kata | Gambar | Bunyi |\n|---|---|---|---|---|\n"
md += "".join(f"| {k} | {fmt(a)}-{fmt(b)} | {v} | {s} | {f} |\n" for (k, _, v, s, f), (a, b) in zip(B, T))
md += "\n## Sebenar\n- Laluan landasan, garis pantai, jalan, Tambak Johor dan tapak 3,068 bangunan: data OpenStreetMap (© OpenStreetMap contributors, ODbL), skala sebenar.\n- Cerucuk 2 m / 30 m, 919 segmen (satu kontraktor belah Johor), rentang penyambung 17.1 m / 340 tan, kaedah penimbang di Tambak Johor: sumber dalam `SCRIPT.md`.\n\n## Ilustrasi\n- Rupa bangunan dan ketinggian yang tiada dalam data, mesin, warna, lapisan tanah, dalam air, susunan limbungan.\n- Kedudukan tiang di antara tiang yang diketahui; hujung satu bangunan lama tepi Tambak dipendekkan supaya tiang nampak.\n- Syot 5 (tiang senget), 10 (kren tak larat) dan 16 (penyangga merah) menunjukkan masalah, bukan kejadian sebenar.\n- Syot 24: pekerja berkumpul ialah gambaran, bukan rekod majlis.\n"
open(os.path.join(R, "STORYBOARD.md"), "w").write(md); print("dur", round(END, 1), [(b[0], round(y - x, 2)) for b, (x, y) in zip(B, T)], os.path.getsize(os.path.join(R, "boards", "storyboard-page.html")) // 1024, "KB")
