#!/usr/bin/env python3
"""python3 tools/make_board.py : boards/storyboard-page.html, boards/storyboard.jpg and STORYBOARD.md from boards/stills + SCRIPT.md."""
import base64, html, io, os, re
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ST = os.path.join(R, "boards", "stills")
vo = [m[1] for m in re.findall(r"^(\d+)\. (Kau|Tapi|Jadi|Dan|Okey|Habis|Sebab|Kaki|Tak|Beribu)(.*)$", open(os.path.join(R, "SCRIPT.md")).read().split("## Tajuk")[0], re.M) for m in [(0, m[1] + m[2])]]
B = [  # what we see | foley
 ("Menara konkrit naik tingkat demi tingkat dari tapak berlumpur. Kamera paras tanah, mendongak.", "Dentum papak konkrit, makin laju"),
 ("Langit mendung. Angin tolak menara sampai melentur.", "Tiupan angin pendek, besi berkeriut"),
 ("Dekat dengan pekerja di tingkat 30. Konkrit basah dituang dari baldi kren ke dalam acuan tiang.", "Konkrit basah dituang, ketuk padu"),
 ("Menara menghentak tanah, turun sikit. Habuk keluar, tanah di bawah merekah.", "Dentum berat, tanah merekah"),
 ("Tanah dibelah. Kiri batu lembut, kanan batu kapur berlubang. Menara mula senget.", "Batu kecil jatuh dalam lubang"),
 ("Seluruh menara bergerak ke kiri, tinggalkan tapak lama bertanda merah.", "Batu diseret, berhenti dengan dentum"),
 ("Kamera turun jauh ke bawah tanah sampai jumpa batu keras.", "Titisan air, bunyi ruang dalam"),
 ("Tiang konkrit masuk ke bawah satu demi satu, macam akar.", "Gerudi, hentak setiap tiang"),
 ("Menara pertama dah tinggi, menara kedua baru bermula. Jentera penuh di tapak.", "Detik jam, kren hidup"),
 ("Dua menara naik berlumba, jaring hijau lawan jaring biru. Kamera ikut naik.", "Hon tapak, ketukan besi dua belah"),
 ("Lampu kecemasan merah. Orang berkumpul di tepi lantai, depan mereka kosong.", "Loceng penggera, tapak kaki"),
 ("Jambatan diangkat dengan kabel dari bawah sampai tingkat 41.", "Kabel tegang, klik masuk tempat"),
 ("Dua menara melentur ke arah bertentangan. Jambatan di tengah.", "Besi berkeriut kiri dan kanan"),
 ("Kamera masuk ke jambatan dari bawah. Semua bunyi berhenti.", "Senyap, satu keriut kecil"),
 ("Dekat hujung jambatan: gelongsor keluar dan masuk atas landasan.", "Laci ditarik dan ditolak"),
 ("Dekat bebola di kaki jambatan, berpusing ikut gerak menara.", "Sendi besi berpusing, klik halus"),
 ("Kaca dan keluli menyapu naik ke puncak. KLCC siap, dilihat dari tasik.", "Panel besi, tik tik tik ke atas"),
 ("Gambar jadi hitam putih dan kaku.", "Satu ketukan, lepas tu senyap"),
 ("Malam. Beribu pekerja berdiri menghadap menara yang menyala. Tahan dua saat, habis.", "Tapak kaki ramai, berhenti serentak"),
]
assert len(vo) == len(B) == 19, (len(vo), len(B))
t = 0; T = []
for i, v in enumerate(vo): d = len(v.split()) / 2.5 + (0.35 if i in (16, 17) else 0.1) + (2 if i == 18 else 0); d = max(d, 1.0); T.append((t, t + d)); t += d
fmt = lambda x: f"{int(x // 60)}:{x % 60:04.1f}"
def b64(f, w): im = Image.open(f).convert("RGB"); im = im.resize((w, im.height * w // im.width), Image.LANCZOS); b = io.BytesIO(); im.save(b, "JPEG", quality=80); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
def beat(v): m = re.match(r"(Tapi|Jadi)\b(.*)", v); return f'<b class="{m[1].lower()}">{m[1]}</b>{html.escape(m[2])}' if m else html.escape(v)
cards = "".join(f'<li><img src="{b64(os.path.join(ST, f"shot-{i+1:02d}.jpg"), 420)}" alt="Syot {i+1}: {html.escape(s)}" loading="lazy"><div><small>Syot {i+1}, {fmt(a)} hingga {fmt(b)}</small><h3>{beat(v)}</h3><p>{s}</p><p class="s">Bunyi: {f}</p></div></li>' for i, (v, (s, f), (a, b)) in enumerate(zip(vo, B, T)))
P = open(os.path.join(R, "tools", "board_template.html")).read().replace("{{CARDS}}", cards).replace("{{HERO}}", b64(os.path.join(R, "boards", "hero.jpg"), 1000)).replace("{{DUR}}", str(round(t)))
open(os.path.join(R, "boards", "storyboard-page.html"), "w").write(P)
w, h, c = 300, 533, 7; S = Image.new("RGB", (c * w, 3 * h), "#111417"); D = ImageDraw.Draw(S)
for i in range(19):
    x, y = i % c * w, i // c * h; S.paste(Image.open(os.path.join(ST, f"shot-{i+1:02d}.jpg")).resize((w, h), Image.LANCZOS), (x, y)); D.rectangle((x + 8, y + 8, x + 46, y + 36), fill="#15181d"); D.text((x + 16, y + 11), str(i + 1), fill="white", font_size=19)
S.save(os.path.join(R, "boards", "storyboard.jpg"), quality=86)
md = "# KLCC: storyboard v2 (rupa realistik)\n\nStatus: tunggu kelulusan. Anggaran %d s, 1080x1920, 30 fps, 19 syot. Masa sebenar ikut suara.\nKod syot: `v2/assets/film.js`, dunia 3D: `v2/assets/`. Bina semula: `cd v2 && node tools/stills.mjs ../boards/stills 1080 1920 1,2,3` (senarai syot), kemudian `python3 tools/make_board.py`.\n\n| # | Masa | Suara | Gambar | Bunyi |\n|---|---|---|---|---|\n" % round(t)
md += "".join(f"| {i+1} | {fmt(a)}-{fmt(b)} | {v} | {s} | {f} |\n" for i, (v, (s, f), (a, b)) in enumerate(zip(vo, B, T)))
md += "\n## Sengaja dibesar-besarkan atau dipermudahkan\n- Goyangan menara dibesarkan banyak kali ganda supaya nampak.\n- Bandar ikut tapak bangunan dan jalan sebenar (OpenStreetMap), tapi muka bangunan jiran dilukis ringkas.\n- Warna jaring hijau dan biru untuk beza pasukan. Jentera, lapisan tanah, bilangan tiang, bentuk landasan gelongsor dan bebola kaki ialah ilustrasi.\n- Syot 11 guna lampu kecemasan, bukan menara kembar terbakar (elak nampak macam 9/11).\n\n## Masih kena buat masa build\n- Syot panjang (5, 9, 15) perlu tukar sudut di tengah supaya ada gambar baru setiap 2-3 saat.\n- Kredit OpenStreetMap di kad akhir.\n- Baca penuh sumber untuk jambatan gelongsor dan kaki berpusing sebelum render akhir (lihat SCRIPT.md).\n"
open(os.path.join(R, "STORYBOARD.md"), "w").write(md); print("dur", round(t, 1), os.path.getsize(os.path.join(R, "boards", "storyboard-page.html")) // 1024, "KB")
