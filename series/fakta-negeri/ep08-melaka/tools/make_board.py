#!/usr/bin/env python3
"""Builds the storyboard page (self-contained HTML, stills embedded) for this project."""
import base64, io, os, sys, html
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ST = os.path.join(ROOT, "boards", "stills")
SEGS = [
 ('Hook', '0–7.7 s', 'frame-00-at-3s.png', 'Tahun 2015, sekumpulan pelancong asing berbogel di puncak gunung paling tinggi di Malaysia…', 'Satelit dari angkasa menjunam ke Sabah.', 'dengung angkasa, whoosh'),
 ('…gunung itu bergegar', '7 s', 'frame-01-at-7.05s.png', 'Enam hari kemudian… gunung itu BERGEGAR.', 'GELOMBANG KEJUTAN atas Kinabalu: kilat, gelang, skrin bergegar + zum hentak.', 'dentuman besar + gegaran'),
 ('Gunung Kinabalu', '7.7–10.9 s', 'frame-02-at-9.9s.png', 'Ini Gunung Kinabalu, di Sabah. Tingginya 4,095 meter.', 'SABAH TERANGKAT 3D (dinding, bayang, sempadan emas), pin KINABALU, kaunter 0 → 4,095 m.', '‘whoom’ angkat, tik kiraan'),
 ('30 Mei 2015', '10.9–14 s', 'frame-03-at-12.5s.png', 'Pada 30 Mei 2015, mereka bergambar tanpa pakaian di puncaknya…', 'Flow 1: pendaki (berpakaian) di puncak waktu subuh. Chip 📅 30 MEI 2015.', 'angin puncak'),
 ('Tular', '14–16.5 s', 'frame-04-at-15.4s.png', '…dan gambar itu tular.', 'GAMBAR SEBENAR puncak Kinabalu, cop merah ‘TULAR’ hentak.', 'hentakan cop, notifikasi telefon'),
 ('5 Jun · 7:15 pagi', '16.5–19 s', 'frame-05-at-17.8s.png', 'Pada 5 Jun, jam 7:15 pagi…', 'Satelit condong menjunam dari Sabah ke Kinabalu. Chip 🕖 5 JUN 2015 · 7:15 PAGI.', 'detik jam, riser'),
 ('GEMPA 6.0', '19–21 s', 'frame-06-at-19.6s.png', '…gempa bumi 6.0 magnitud…', 'GELOMBANG KEJUTAN di pusat gempa, kaunter 0.0 → 6.0 MAGNITUD, skrin bergegar.', 'dentuman + gemuruh bumi'),
 ('30 saat', '21–22.6 s', 'frame-07-at-21.6s.png', '…menggegarkan Ranau selama 30 saat.', 'Zon merah meresap dari pusat gempa, pemasa 0 → 30 SAAT, label PUSAT GEMPA & PUNCAK.', 'gemuruh berterusan'),
 ('Batu runtuh', '22.6–24.2 s', 'frame-08-at-23.4s.png', 'Batu-batu besar runtuh.', 'Flow 2: batu besar runtuh, debu.', 'batu runtuh'),
 ('Telinga Keldai patah', '24.2–26.2 s', 'frame-09-at-25.3s.png', 'Salah satu puncaknya, Telinga Keldai, patah.', 'Flow 3: puncak kembar patah. Inset GAMBAR SEBENAR Telinga Keldai tahun 2007 (sebelum patah).', 'retak + hentak'),
 ('18 terkorban', '26.2–29.9 s', 'frame-10-at-28.3s.png', '18 pendaki terkorban, termasuk murid dan guru dari Singapura.', 'Flow 4 (pudar warna): helikopter menyelamat. Angka 18 senyap, pecahan negara. Tiada mangsa ditunjuk.', 'bunyi diturunkan, pad sayu'),
 ('Tempat suci', '29.9–35.4 s', 'frame-11-at-33s.png', 'Bagi masyarakat Kadazan-Dusun, Kinabalu ialah tempat suci, tempat roh nenek moyang bersemadi.', 'Chip ungu KEPERCAYAAN. GAMBAR SEBENAR Kinabalu dari Kundasang, kad ‘Kinabalu = tempat suci’.', 'pad mistik, angin'),
 ('Semangat marah?', '35.4–37.1 s', 'frame-12-at-36.2s.png', 'Ramai percaya semangat gunung sedang marah.', 'Teks merah ‘Semangat gunung MARAH?’.', 'dengung rendah'),
 ('Upacara bobolian', '37.1–42.4 s', 'frame-13-at-40s.png', 'Dua minggu kemudian, bobolian mengadakan upacara, dan kerbau disembelih…', 'Flow 5: bobolian berdoa. Kad 20 JUN 2015 · Bobolian & korban kerbau. Kerbau tak ditunjuk.', 'gong perlahan, alunan'),
 ('Keratan akhbar', '42.4–45 s', 'frame-14-at-44s.png', 'Empat pelancong itu dipenjara 3 hari, didenda RM5,000…', 'Kad KERATAN AKHBAR (tajuk berita The Star, 12 Jun 2015), kad 3 HARI PENJARA muncul.', 'kertas, hentak'),
 ('Hukuman', '45–46.8 s', 'frame-15-at-45.9s.png', '…dan dihantar pulang.', 'Tiga kad: 3 HARI · RM5K · ✈ DIHANTAR PULANG. Nota: tuduhan perbuatan lucah, BUKAN menyebabkan gempa.', 'tiga ‘ping’'),
 ('Kata saintis', '46.8–51.2 s', 'frame-16-at-49.5s.png', 'Tapi saintis kata, punca gempa ialah pergerakan sesar di bawah gunung.', 'Chip biru SAINS. Flow 6: keratan sesar bawah gunung. Kad ‘Sesar bergerak’.', 'bunyi sains, dengung'),
 ('A atau B?', '51.2–55.7 s', 'frame-17-at-54.5s.png', 'Jadi korang percaya yang mana? Semangat gunung, atau sesar bumi? Komen!', 'GAMBAR SEBENAR Kinabalu waktu pagi, kad A ‘SEMANGAT GUNUNG’ / B ‘SESAR BUMI’.', 'dua hentakan lembut'),
 ('Penutup siri', '55.7–60 s', 'frame-18-at-57s.png', 'Negeri mana kita patut bongkar lepas ni?', 'Peta Malaysia (Sabah merah), negeri berkelip, CTA, zum keluar.', '‘ping’, whoosh'),
]
def b64(p, w=520):
    im = Image.open(p).convert("RGB"); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=80); return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
cards = "".join(f'''<article class="card"><img src="{b64(os.path.join(ST, s[2]))}" alt="{html.escape(s[0])}, still di {s[1]}">
<div class="meta"><div class="head"><h3>{html.escape(s[0])}</h3><span class="time">{s[1]}</span></div>
<p class="vo">{html.escape(s[3])}</p><p>{html.escape(s[4])}</p><p class="sfx"><span>Bunyi</span>{html.escape(s[5])}</p></div></article>''' for s in SEGS)
script = " ".join(s[3] for s in SEGS)
doc = open(os.path.join(ROOT, "tools", "board_template_fn.html")).read().replace("{{CARDS}}", cards).replace("{{SCRIPT}}", html.escape(script))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "boards", "storyboard-page.html")
open(out, "w").write(doc); print(out, os.path.getsize(out) // 1024, "KB")
