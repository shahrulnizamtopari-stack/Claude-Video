#!/usr/bin/env python3
"""python3 tools/make_board.py : boards/storyboard-page.html, boards/storyboard.jpg and STORYBOARD.md from boards/stills. Times come from the voiceover with its long gaps trimmed."""
import base64, html, io, os, re, subprocess, sys
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ST = os.path.join(R, "boards", "stills"); V = os.path.join(R, "v1")
# key | voice second where the shot starts | line in plain Malay (subtitles) | picture | sound
B = [
 ("1", 0, "Kau nak bina pelantar minyak tengah laut Terengganu.", "Air laut dibelah. Pelantar siap di atas, lapan kaki besi turun sampai ke dasar. Tajuk di langit.", "Ombak, angin laut, besi berdengung"),
 ("2", 3.03, "200 kilometer dari pantai.", "Kamera naik tinggi. Satu bot kecil, laut kosong sampai ke kaki langit. Label 200 km.", "Enjin bot makin jauh"),
 ("3", 5.13, "Tapi air dia 64 meter dalam.", "Air dibelah, kamera turun dari bot ke dasar. Garis ukur 64 m.", "Tenggelam, tekanan air"),
 ("4", 7.61, "Tak ada tempat nak pijak.", "Dari dasar laut pandang ke atas. Perut bot nampak kecil, ikan berpusing.", "Buih, dengung bawah air"),
 ("5", 9.76, "Jadi kau bina kaki dia di darat dulu. Baring.", "Limbungan. Kaki besi gergasi baring, pekerja nampak kecil di bawahnya.", "Kimpalan, tukul besi"),
 ("6", 13.04, "5,500 tan.", "Dari udara: kaki 70 meter baring tepi dermaga. Label 5,500 tan.", "Dentum berat"),
 ("7", 15.20, "Kau hantar dia naik tongkang.", "Tongkang ditunda di laut, kaki baring lebih lebar daripada tongkang.", "Tali tunda tegang, air dibelah"),
 ("8", 16.91, "Tapi sampai sana, dia baring lagi.", "Dari paras air, matahari di belakang. Tongkang berhenti, kaki masih baring.", "Enjin mati, besi berderit"),
 ("9", 19.76, "Jadi kau masukkan air dalam kaki dia, sikit-sikit.", "Satu kaki dibelah memanjang. Air masuk, paras dalam paip naik.", "Air mencurah dalam paip"),
 ("10", 23.35, "Satu hujung tenggelam, dia pun tegak.", "Air laut dibelah. Hujung bawah turun, seluruh kaki berpusing sampai tegak di dasar.", "Besi mengerang, buih, dentum di dasar"),
 ("11", 26.10, "Tapi nanti tengkujuh datang. Ombak boleh tolak dia tumbang.", "Hujan lebat, ombak lebih tinggi daripada kaki. Kamera hampir ditelan air.", "Ribut, ombak menghentam besi"),
 ("12", 30.28, "Jadi kau paku dia ke dasar laut.", "Tanah dibelah. Tukul kuning menghentak cerucuk jauh ke bawah dasar.", "Hentakan bertalu-talu"),
 ("13", 32.86, "Tinggal bahagian atas. 18,000 tan.", "Bahagian atas pelantar di limbungan, berdiri atas penyangga. Label 18,000 tan.", "Dentum berat, kren jauh"),
 ("14", 36.16, "Tiga kali ganda berat kaki dia.", "Tiga kaki jatuh bersusun satu demi satu di sebelah bahagian atas.", "Tiga hentakan"),
 ("15", 38.33, "Kren biasa tak larat.", "Kren terapung cuba angkat. Tali tegang, tongkangnya senget, beban tak berganjak.", "Tali meregang, enjin meraung"),
 ("16", 40.10, "Jadi kau bawa dia atas kapal,", "Kapal besar geladak rata membawa seluruh bahagian atas merentas laut.", "Enjin kapal, haluan membelah air"),
 ("17", 42.06, "masuk celah kaki tu.", "Buritan kapal menyelinap masuk antara dua baris kaki kuning.", "Air berkocak, bot tunda"),
 ("18", 43.97, "Lepas tu kau tak angkat apa-apa.", "Rapat ke paras air: kon di atas, corong di bawah, tinggal beberapa meter.", "Senyap, air menampar besi"),
 ("19", 46.10, "Kau tenggelamkan kapal tu sikit.", "Air dibelah. Kapal ambil air dan turun perlahan bersama bahagian atas.", "Air masuk tangki, besi turun"),
 ("20", 48.01, "Pelantar pun duduk atas kaki dia.", "Dekat: kon besi masuk ke dalam corong kaki.", "Besi bertemu besi"),
 ("21", 50.66, "Kau baru je bina Tapis R.", "Pelantar siap waktu petang, bot tunda beredar.", "Semua bunyi bercantum"),
 ("22", 52.76, "Tak.", "Hitam putih. Laut kosong.", "Satu ketukan, lepas tu senyap"),
 ("23", 53.48, "Pekerja yang bina. 24 juta jam.", "Pekerja penuhkan pelantar helikopter, kamera undur. Label 24 juta jam. Tahan sekejap, habis.", "Tapak kaki ramai, angin laut"),
]
P = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), (-[\d.]+)\]", subprocess.run([sys.executable, os.path.join(V, "tools/trim_gaps.py"), os.path.join(V, "assets/voiceover.wav"), "0.20", "49.68:0.36,52.26:0.45,53.11:0.38"], capture_output=True, text=True).stdout)]
tm = lambda x: x + sum(d for a, d in P if a < x) - (.08 if x else 0)
S0 = [tm(b[1]) for b in B]; END = 47.9; T = list(zip(S0, S0[1:] + [END])); N = len(B)
fmt = lambda x: f"{int(x // 60)}:{x % 60:04.1f}"; im = lambda k: Image.open(os.path.join(ST, k + ".jpg")).convert("RGB")
def b64(m, w, q=80): m = m.resize((w, m.height * w // m.width), Image.LANCZOS); b = io.BytesIO(); m.save(b, "JPEG", quality=q); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
def beat(v): m = re.match(r"(Tapi|Jadi)\b(.*)", v); return f'<b class="{m[1].lower()}">{m[1]}</b>{html.escape(m[2])}' if m else html.escape(v)
cards = "".join(f'<li><img src="{b64(im(k), 420)}" alt="Syot {k}: {html.escape(s)}" loading="lazy"><div><small>Syot {k}, {fmt(a)} hingga {fmt(b)}</small><h3>{beat(v)}</h3><p>{s}</p><p class="s">Bunyi: {f}</p></div></li>' for (k, _, v, s, f), (a, b) in zip(B, T))
h = im("1"); pg = open(os.path.join(R, "tools", "board_template.html")).read().replace("{{CARDS}}", cards).replace("{{HERO}}", b64(h, 1000)).replace("{{DUR}}", str(round(END))).replace("{{N}}", str(N))
open(os.path.join(R, "boards", "storyboard-page.html"), "w").write(pg)
w, hh, c = 300, 533, 6; S = Image.new("RGB", (c * w, -(-N // c) * hh), "#111417"); D = ImageDraw.Draw(S)
for i, b in enumerate(B): x, y = i % c * w, i // c * hh; S.paste(im(b[0]).resize((w, hh), Image.LANCZOS), (x, y)); D.rectangle((x + 8, y + 8, x + 52, y + 36), fill="#15181d"); D.text((x + 14, y + 11), b[0], fill="white", font_size=19)
S.save(os.path.join(R, "boards", "storyboard.jpg"), quality=86)
md = f"# Tapis R: storyboard\n\nStatus: tunggu kelulusan. {END:.1f} s ikut VO sebenar (gap dirapatkan), 1080x1920, 30 fps, {N} syot.\nKod syot: `v1/assets/film.js`. Bina semula: `cd v1 && node tools/stills.cjs ../boards/stills 1080 1920 1 2 14:1.45:1.6` (syot:saat:panjang), kemudian `python3 tools/make_board.py`.\nVO loghat Terengganu, sari kata Bahasa Melayu biasa.\n\n| Syot | Masa | Sari kata | Gambar | Bunyi |\n|---|---|---|---|---|\n"
md += "".join(f"| {k} | {fmt(a)}-{fmt(b)} | {v} | {s} | {f} |\n" for (k, _, v, s, f), (a, b) in zip(B, T))
md += "\n## Sebenar\n- 200 km, 64 m, kaki lapan tiang 70 m / 5,500 tan, tongkang 150 x 40 m, bahagian atas 18,000 tan / 120 x 70 m, kapal Black Marlin, float-over, 24 juta jam (seluruh projek Tapis EOR): sumber dalam `SCRIPT.md`.\n\n## Ilustrasi\n- Rupa bahagian atas, warna, corak rangka kaki, rupa kapal, bot tunda dan limbungan. Tiada gambar rujukan digunakan.\n- Syot 9, 10, 12: cara kaki ditegakkan, bilangan dan dalam cerucuk ikut kaedah biasa industri, bukan rekod Tapis R. Cara kaki turun dari tongkang tak dijumpai, jadi tak ditunjuk.\n- Syot 14 (tiga kaki bersusun) dan 15 (kren tak larat) ialah perbandingan, bukan kejadian.\n- Syot 11 (ribut) dan lapisan tanah ialah ilustrasi.\n"
open(os.path.join(R, "STORYBOARD.md"), "w").write(md); print("dur", round(END, 1), [(b[0], round(y - x, 2)) for b, (x, y) in zip(B, T)], os.path.getsize(os.path.join(R, "boards", "storyboard-page.html")) // 1024, "KB")
