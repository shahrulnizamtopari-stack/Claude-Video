#!/usr/bin/env python3
"""python3 tools/make_board.py : boards/storyboard-page.html, boards/storyboard.jpg and STORYBOARD.md from boards/stills. Times come from the voiceover with its long gaps trimmed."""
import base64, html, io, json, os, re, subprocess, sys
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ST = os.path.join(R, "boards", "stills"); V = os.path.join(R, "v1")
# picture | sound, one per shot; cut times and subtitle lines come from v1/assets/timing.js
Q = [
 ("Dalam stadium siap. Satu kabel putus, cincin bumbung senget dan jatuh sebelah. Tajuk di langit.", "Kabel putus menyentap, besi mengerang"),
 ("Tribun penuh, kiraan naik sampai 87,000.", "Sorakan ramai"),
 ("Tiang naik satu-satu depan tribun, bayang jatuh atas padang.", "Dentum konkrit berturut-turut"),
 ("Dari tempat duduk penonton. Tiang betul-betul depan mata.", "Sorakan jadi tenggelam"),
 ("Semua tiang dicabut serentak ke langit, padang nampak semula.", "Tiang tercabut, angin menyedut"),
 ("Sekeping bumbung menganjur dari tepi atas. Garis ukur 66 m.", "Besi menggeser keluar"),
 ("Rasuk besi merah ditolak keluar, masih lurus.", "Rantai, besi berlaga"),
 ("Hujung rasuk melentur ke bawah. Anak panah berat sendiri.", "Besi mengerang panjang"),
 ("Gelendong kabel besar atas padang, pekerja menarik.", "Gelendong berpusing"),
 ("Kabel terkulai atas kerusi. Label Lembik.", "Kabel jatuh longgar"),
 ("Kabel yang sama ditarik tegang dan bergetar. Label Tegang.", "Bunyi tali tegang, bergetar"),
 ("Kabel muncul keliling stadium, kiraan sampai 36 pasang.", "Tegang satu demi satu, keliling"),
 ("Dari atas. Anak panah semua menghala ke tengah.", "Dengung rendah makin kuat"),
 ("Tepi luar condong ke dalam ikut tarikan.", "Struktur mengerang"),
 ("Kren memasang gelang besi putih di tepi atas, tapak masih tanah.", "Kren, dentum besi, kimpalan"),
 ("Terus dari atas. Hujung kabel berhenti di tepi padang, tengah kosong.", "Senyap, angin"),
 ("Dari padang. Hujung kabel tergantung di langit, tak ada tempat ikat.", "Hujung kabel berayun"),
 ("Dua gelang siap, satu atas satu bawah, dengan tiang pendek di antaranya.", "Pengapit mengunci, klik"),
 ("Dari padang ke atas. Dua gelang terapung, tiada apa di bawahnya.", "Angin tinggi"),
 ("Basikal tua depan stadium.", "Loceng basikal"),
 ("Rapat pada roda. Label Rim, Jejari, Hab ikut suara. Roda ini pun 36 jejari.", "Roda berpusing, tik tik"),
 ("Terus dari atas. Rangka bumbung nampak macam roda tadi.", "Dentum lembut"),
 ("Bumbung kain beralun, daun mula terbang.", "Kain berkibar"),
 ("Angin menolak kain naik dari bawah. Anak panah ke atas.", "Tiupan angin kuat"),
 ("Kabel bawah menyala jingga, tahan berat ke bawah.", "Kabel bawah tegang"),
 ("Kabel atas menyala jingga, tahan tarikan angin ke atas.", "Kabel atas tegang, angin reda"),
 ("Kain putih terhampar keliling, petak demi petak.", "Kain dibuka, ditarik"),
 ("Dari bawah. Cahaya matahari tembus kain.", "Kain bergetar perlahan"),
 ("Lima padang bola disusun sebelah stadium, luas bumbung 38,500 m².", "Lima hentakan pendek"),
 ("Malam. Seluruh stadium bercahaya emas.", "Sorakan stadium penuh"),
 ("Hitam putih. Tapak kosong, tiada stadium.", "Semua bunyi mati"),
 ("Pekerja berdiri depan stadium siap. Habis.", "Tapak kaki ramai, angin"),
]
C, SB, END = json.loads(subprocess.run(["node", "--input-type=module", "-e", f'import("file://{V}/assets/timing.js").then((m) => console.log(JSON.stringify([m.CUTS, m.SUBS, m.DUR])))'], capture_output=True, text=True, check=True).stdout)
B = [(k, t, next((x for a, _, x in SB if a >= t - 0.2), "") if k != "2" else SB[0][2], *q) for (k, t), q in zip(C, Q)]; assert len(B) == len(Q) == 32
S0 = [b[1] for b in B]; T = list(zip(S0, S0[1:] + [END])); N = len(B)
fmt = lambda x: f"{int(x // 60)}:{x % 60:04.1f}"; im = lambda k: Image.open(os.path.join(ST, k + ".jpg")).convert("RGB")
def b64(m, w, q=80): m = m.resize((w, m.height * w // m.width), Image.LANCZOS); b = io.BytesIO(); m.save(b, "JPEG", quality=q); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
def beat(v): m = re.match(r"(Tapi|Jadi)\b(.*)", v); return f'<b class="{m[1].lower()}">{m[1]}</b>{html.escape(m[2])}' if m else html.escape(v)
cards = "".join(f'<li><img src="{b64(im(k), 420)}" alt="Syot {k}: {html.escape(s)}" loading="lazy"><div><small>Syot {k}, {fmt(a)} hingga {fmt(b)}</small><h3>{beat(v)}</h3><p>{s}</p><p class="s">Bunyi: {f}</p></div></li>' for (k, _, v, s, f), (a, b) in zip(B, T))
h = im("1"); pg = open(os.path.join(R, "tools", "board_template.html")).read().replace("{{CARDS}}", cards).replace("{{HERO}}", b64(h, 1000)).replace("{{DUR}}", str(round(END))).replace("{{N}}", str(N))
open(os.path.join(R, "boards", "storyboard-page.html"), "w").write(pg)
w, hh, c = 300, 533, 8; S = Image.new("RGB", (c * w, -(-N // c) * hh), "#111417"); D = ImageDraw.Draw(S)
for i, b in enumerate(B): x, y = i % c * w, i // c * hh; S.paste(im(b[0]).resize((w, hh), Image.LANCZOS), (x, y)); D.rectangle((x + 8, y + 8, x + 52, y + 36), fill="#15181d"); D.text((x + 14, y + 11), b[0], fill="white", font_size=19)
S.save(os.path.join(R, "boards", "storyboard.jpg"), quality=86)
md = f"# Stadium Bukit Jalil: storyboard\n\nStatus: diluluskan, video akhir siap. {END:.1f} s ikut VO sebenar (gap dirapatkan), 1080x1920, 30 fps, {N} syot.\nKod syot: `v1/assets/film.js`. Bina semula: `python3 tools/stills.py boards/stills 1080 1920`, kemudian `python3 tools/make_board.py`.\nVO loghat Terengganu, sari kata Bahasa Melayu biasa.\n\n| Syot | Masa | Sari kata | Gambar | Bunyi |\n|---|---|---|---|---|\n"
md += "".join(f"| {k} | {fmt(a)}-{fmt(b)} | {v} | {s} | {f} |\n" for (k, _, v, s, f), (a, b) in zip(B, T))
md += "\n## Sebenar\n- Bentuk stadium, 36 petak bumbung, bukaan tengah, jalan dan bangunan sekeliling: data OpenStreetMap (© OpenStreetMap contributors, ODbL).\n- Sistem roda berjejari, satu gelang luar, dua gelang dalam, 66 m, 38,500 m2: sumber dalam `SCRIPT.md`.\n\n## Ilustrasi\n- Urutan pemasangan, kren, gelendong, ketinggian gelang (dianggar dari gambar) dan rupa bangunan sekeliling.\n- Syot 1, 3, 4, 7, 8, 14 dan 24 menunjukkan apa jadi kalau salah, bukan kejadian sebenar.\n- Syot 32: pekerja berkumpul ialah gambaran, bukan rekod majlis.\n"
open(os.path.join(R, "STORYBOARD.md"), "w").write(md); print("dur", round(END, 1), [(b[0], round(y - x, 2)) for b, (x, y) in zip(B, T)], os.path.getsize(os.path.join(R, "boards", "storyboard-page.html")) // 1024, "KB")
