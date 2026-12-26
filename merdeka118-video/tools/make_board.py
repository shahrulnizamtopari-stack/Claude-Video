#!/usr/bin/env python3
"""python3 tools/make_board.py : boards/storyboard-page.html, boards/storyboard.jpg and STORYBOARD.md from boards/stills. Times come from the voiceover with its long gaps trimmed."""
import base64, html, io, os, re, subprocess, sys
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ST = os.path.join(R, "boards", "stills"); V = os.path.join(R, "v1")
# key | voice second where the shot starts | line in plain Malay (subtitles) | picture | sound
B = [
 ("1", 0, "Kau nak bina menara kedua tertinggi di dunia.", "Puncak Merdeka 118 atas langit KL, mercu tengah naik. KLCC nampak kecil di belakang.", "Angin tinggi, besi bergeser naik"),
 ("2a", 3.38, "Tapi tapak dia sebelah stadium.", "Stadium Merdeka di depan, tapak bina betul-betul di belakangnya.", "Kren berpusing, jentera jauh"),
 ("2b", 5.57, "Korek dalam sikit, tanah tepi boleh runtuh.", "Lubang korekan tanpa dinding. Tebing arah stadium pecah dan menggelongsor masuk.", "Jengkaut mengorek, tebing runtuh"),
 ("3a", 8.55, "Jadi kau bina dinding bulat.", "Lubang yang sama, sekarang ada dinding konkrit bulat. Jentera bekerja di dasar.", "Dum konkrit, jentera di dasar"),
 ("3b", 10.96, "Makin tanah tolak, makin rapat dia mengunci.", "Dari atas: anak panah merah menolak dari semua arah, dinding tak berganjak.", "Tanah menekan, bunyi mengunci"),
 ("4", 13.74, "Tapi menara ni berat gila.", "Tanah dibelah. Menara penuh duduk atas tapak di dasar lubang, kamera turun ke bawah.", "Dentum berat, tanah mengerang"),
 ("5a", 16.19, "Jadi kau tanam 137 tiang.", "Tanah dibelah lagi. Tiang turun satu demi satu, 60 meter ke bawah.", "Tiang masuk tanah bertalu-talu"),
 ("5b", 19.06, "Atas tu, kau tuang konkrit. Lapan kolam Olimpik.", "Enam pam panjang menuang konkrit serentak atas hamparan besi.", "Pam berdenyut, konkrit mencurah"),
 ("6a", 22.47, "Tapi konkrit kena naik 500 meter.", "Kamera panjat rangka menara ikut satu paip oren sampai ke atas.", "Paip bergetar, laju naik"),
 ("6b", 25.05, "Lambat sikit, keras dalam paip.", "Paip dibelah. Konkrit di dalam perlahan, berhenti, kering dan merekah.", "Aliran tersekat, retak"),
 ("7a", 27.12, "Jadi kau buat resepi konkrit sendiri.", "Makmal: kon diangkat, konkrit baru merebak rata atas plat.", "Kon besi diangkat, konkrit merebak"),
 ("7b", 29.59, "Sekali pam, terus sampai atas.", "Tingkat paling atas. Konkrit keluar dari hos, pekerja keliling, KL jauh di bawah.", "Konkrit menyembur, angin"),
 ("8", 31.65, "Tapi makin tinggi, makin kuat angin tolak.", "Ribut. Menara separuh siap melentur perlahan ditolak angin.", "Angin ribut, besi berderit"),
 ("9a", 34.40, "Jadi kau pasang lapan tiang gergasi, ikat dengan teras tengah.", "Tanpa cermin: lapan tiang besar naik, kemudian rangka besi oren mengikat tiang ke teras.", "Tiang naik, besi mengunci"),
 ("9b", 38.42, "Macam kau buka kaki bila berdiri dalam LRT.", "Dalam LRT yang bergoyang, seorang penumpang berdiri dengan kaki terbuka.", "Tren berdetak, brek"),
 ("10a", 41.08, "Tapi atas sana, kilat pun dekat.", "Kilat menyambar sebelah menara.", "Petir pecah"),
 ("10b", 43.65, "Siren bunyi, semua turun.", "Lampu amaran berkelip, pekerja bergegas ke pintu turun.", "Siren, tapak kaki ramai"),
 ("11", 45.94, "Sekarang tinggal mercu. 160 meter. 900 tan lebih.", "Menara dah siap berkaca. Bayang mercu muncul di atas puncak dengan ukurannya.", "Garisan muncul, dua ketukan nombor"),
 ("12", 50.80, "Kren mana nak angkat?", "Kren kecil di puncak cuba capai, mercu jauh lebih tinggi.", "Kren meregang, berhenti"),
 ("13a", 52.30, "Tak payah angkat.", "Rapat: jek hidraulik kuning menolak kaki mercu.", "Hidraulik mendesis"),
 ("13b", 53.56, "Kau tolak dia naik, dari bawah.", "Mercu keluar dari puncak dan terus naik ke langit.", "Besi naik, angin"),
 ("14", 55.93, "Kau baru je bina Merdeka 118.", "Menara siap 678.9 meter, Stadium Merdeka di kaki, Menara KL di belakang.", "Semua bunyi bercantum"),
 ("15", 58.68, "Tak.", "Hitam putih. Lubang bulat yang kosong.", "Satu ketukan, lepas tu senyap"),
 ("16", 59.47, "Lebih 3,000 pekerja yang bina.", "Beribu pekerja penuhkan padang Stadium Merdeka, menara di belakang. Tahan dua saat, habis.", "Tapak kaki ramai, berhenti serentak"),
]
P = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), (-[\d.]+)\]", subprocess.run([sys.executable, os.path.join(V, "tools/trim_gaps.py"), os.path.join(V, "assets/voiceover.wav"), "0.20", "55.21:0.35,58.10:0.45,59.07:0.40"], capture_output=True, text=True).stdout)]
tm = lambda x: x + sum(d for a, d in P if a < x) - (.08 if x else 0)
S0 = [tm(b[1]) for b in B]; END = 53.4; T = list(zip(S0, S0[1:] + [END])); N = len(B)
fmt = lambda x: f"{int(x // 60)}:{x % 60:04.1f}"; im = lambda k: Image.open(os.path.join(ST, k + ".jpg")).convert("RGB")
def b64(m, w, q=80): m = m.resize((w, m.height * w // m.width), Image.LANCZOS); b = io.BytesIO(); m.save(b, "JPEG", quality=q); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
def beat(v): m = re.match(r"(Tapi|Jadi)\b(.*)", v); return f'<b class="{m[1].lower()}">{m[1]}</b>{html.escape(m[2])}' if m else html.escape(v)
cards = "".join(f'<li><img src="{b64(im(k), 420)}" alt="Syot {k}: {html.escape(s)}" loading="lazy"><div><small>Syot {k}, {fmt(a)} hingga {fmt(b)}</small><h3>{beat(v)}</h3><p>{s}</p><p class="s">Bunyi: {f}</p></div></li>' for (k, _, v, s, f), (a, b) in zip(B, T))
h = im("14"); pg = open(os.path.join(R, "tools", "board_template.html")).read().replace("{{CARDS}}", cards).replace("{{HERO}}", b64(h, 1000)).replace("{{DUR}}", str(round(END))).replace("{{N}}", str(N))
open(os.path.join(R, "boards", "storyboard-page.html"), "w").write(pg)
w, hh, c = 300, 533, 6; S = Image.new("RGB", (c * w, -(-N // c) * hh), "#111417"); D = ImageDraw.Draw(S)
for i, b in enumerate(B): x, y = i % c * w, i // c * hh; S.paste(im(b[0]).resize((w, hh), Image.LANCZOS), (x, y)); D.rectangle((x + 8, y + 8, x + 52, y + 36), fill="#15181d"); D.text((x + 14, y + 11), b[0], fill="white", font_size=19)
S.save(os.path.join(R, "boards", "storyboard.jpg"), quality=86)
md = f"# Merdeka 118: storyboard\n\nStatus: tunggu kelulusan. {END:.1f} s ikut VO sebenar (gap dirapatkan), 1080x1920, 30 fps, {N} syot.\nKod syot: `v1/assets/film.js`. Bina semula: `cd v1 && node tools/stills.cjs ../boards/stills 1080 1920 1 2 3:2.6` (syot:saat), kemudian `python3 tools/make_board.py`.\nVO loghat Terengganu, sari kata Bahasa Melayu biasa.\n\n| Syot | Masa | Sari kata | Gambar | Bunyi |\n|---|---|---|---|---|\n"
md += "".join(f"| {k} | {fmt(a)}-{fmt(b)} | {v} | {s} | {f} |\n" for (k, _, v, s, f), (a, b) in zip(B, T))
md += "\n## Sebenar\n- Kedudukan menara, Stadium Merdeka, Stadium Negara, KLCC, Menara KL, jalan dan bangunan sekeliling ikut OpenStreetMap. Bentuk menara ikut garis luar bertingkat dalam peta yang sama.\n- 137 tiang 60 m, rakit 20,000 meter padu, pam 500 m, lapan tiang mega, tiga set outrigger, mercu 160 m / 933 tan ditolak jek, 3,000 pekerja: sumber dalam `SCRIPT.md`.\n\n## Ilustrasi\n- Garis pusat lubang bulat (100 m), lapisan tanah, susunan tiang dan bentuk rakit dianggar daripada isi padu.\n- Syot 2b (tebing runtuh) dan 6b (konkrit keras dalam paip) ialah risiko, bukan kejadian sebenar di tapak ini.\n- Syot 6a: paip dilukis lebih besar. Syot 8: lenturan menara dibesarkan. Syot 10b: rupa siren.\n- Syot 13a dan 13b: susunan jek dan kedudukan mercu sebelum ditolak.\n- Corak cermin dipermudahkan daripada muka bangunan sebenar.\n"
open(os.path.join(R, "STORYBOARD.md"), "w").write(md); print("dur", round(END, 1), [(b[0], round(y - x, 2)) for b, (x, y) in zip(B, T)], os.path.getsize(os.path.join(R, "boards", "storyboard-page.html")) // 1024, "KB")
