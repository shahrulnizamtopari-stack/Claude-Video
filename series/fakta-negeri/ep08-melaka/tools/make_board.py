#!/usr/bin/env python3
"""Builds the storyboard page (self-contained HTML, stills embedded) for this project."""
import base64, io, os, sys, html
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ST = os.path.join(ROOT, "boards", "stills")
SEGS = [
 ('HOOK', '0–4 s', 'frame-00-at-2.5s.png', 'Kubu paling terkenal di Malaysia… tapi yang tinggal hari ni cuma sebuah pintu.', 'Satelit dari angkasa menjunam ke Melaka.', 'dengung angkasa, whoosh'),
 ('Sebuah pintu', '4–6 s', 'frame-01-at-5s.png', '…cuma sebuah pintu.', 'Kad GAMBAR SEBENAR Porta de Santiago muncul atas peta: ‘YANG TINGGAL: SEBUAH PINTU’.', '‘ting’ + hentakan'),
 ('Sakit hati', '6–8.2 s', 'frame-02-at-7.4s.png', 'Dan cerita di sebalik pintu ni buat aku sakit hati.', 'MELAKA TERANGKAT 3D, berdenyut merah, teks merah ‘…buat sakit hati’.', 'dengung rendah, degup'),
 ('Pelabuhan kaya', '8.2–11.6 s', 'frame-03-at-10s.png', 'Tahun 1500-an, Melaka pelabuhan paling kaya di Timur.', 'Flow 2: pelabuhan Melaka penuh jong dan kapal dagang.', 'ombak, pasar, loceng'),
 ('Leher Venice', '11.6–15 s', 'frame-04-at-13.3s.png', 'Sampai orang Portugis kata, siapa kuasai Melaka, dia cekik leher Venice.', 'Satelit pantai Melaka, kad petikan Tomé Pires.', 'pad megah'),
 ('Dari Goa', '15–17.8 s', 'frame-05-at-16.5s.png', 'Pada 1 Julai 1511, Afonso de Albuquerque tiba…', 'ANAK PANAH MERAH atas glob dari GOA ke MELAKA. Chip 📅 1 JULAI 1511.', 'whoosh panjang, gendang perang mula'),
 ('18 kapal, 1,200 tentera', '17.8–20.3 s', 'frame-06-at-19.4s.png', '…dengan kira-kira 18 kapal dan 1,200 tentera.', 'Flow 1: armada kapal Portugis. Kaunter 18 KAPAL dan 1,200 TENTERA.', 'tik kiraan, hon kapal'),
 ('Serang jambatan', '20.3–22.8 s', 'frame-07-at-21.6s.png', 'Mereka serang jambatan sungai, nadi kota Melaka.', 'Flow 3: pertempuran di jambatan, asap meriam.', 'meriam, tembakan'),
 ('Melaka JATUH', '22.8–24.8 s', 'frame-08-at-23.8s.png', 'Bulan Ogos, Melaka jatuh.', 'GELOMBANG KEJUTAN + skrin bergegar atas Melaka, cop merah ‘JATUH · OGOS 1511’, negeri jadi merah.', 'dentuman besar'),
 ('Sultan berundur', '24.8–26 s', 'frame-09-at-25.4s.png', 'Sultan Mahmud Shah terpaksa berundur.', 'Anak panah putih putus-putus keluar dari Melaka: ‘SULTAN BERUNDUR · ke Pagoh, kemudian Bintan’.', 'whoosh sayu'),
 ('REHOOK 1', '26–28.5 s', 'frame-10-at-27.4s.png', 'Tapi bahagian paling pedih… bukan kekalahan tu.', 'Skrin GELAP penuh: ‘Bahagian paling PEDIH…’ lalu ‘bukan kekalahan tu.’', 'semua senyap, dengung rendah'),
 ('Batu masjid & makam', '28.5–32.5 s', 'frame-11-at-30.9s.png', 'Untuk bina kubu A Famosa, Portugis robohkan masjid dan makam orang Melaka…', 'Flow 4: buruh angkat batu. Kad ‘Batu MASJID & MAKAM → dijadikan dinding kubu’. Masjid tak ditunjuk diroboh.', 'hentakan berat, pahat batu'),
 ('Tapak A Famosa', '32.5–35 s', 'frame-12-at-33.8s.png', '…dan guna batunya untuk dinding kubu.', 'Satelit condong menjunam ke Bukit St. Paul, label TAPAK A FAMOSA.', 'whoosh'),
 ('130 tahun', '35–37.4 s', 'frame-13-at-36.6s.png', 'Kubu tu berdiri 130 tahun bawah Portugis…', 'Zon MERAH meresap, kaunter tahun 1511 → 1641.', 'detik jam laju'),
 ('Belanda 1641', '37.4–39.2 s', 'frame-14-at-38.2s.png', '…sampai Belanda rampas pada 1641.', 'Zon bertukar OREN (Belanda), ‘BELANDA AMBIL ALIH’.', 'hentakan'),
 ('Diletupkan', '39.2–42.4 s', 'frame-15-at-40.4s.png', 'Awal 1800-an, British letupkan kubu itu.', 'Flow 5: tentera British letupkan dinding. GELOMBANG KEJUTAN + skrin bergegar.', 'letupan besar'),
 ('REHOOK 2', '42.4–45.7 s', 'frame-16-at-43.8s.png', 'Dan yang selamatkan pintu terakhir ni… bukan orang kita, tapi Stamford Raffles.', 'Gambar sebenar pintu ±1905, ‘BUKAN ORANG KITA…’ lalu nama Stamford Raffles.', 'senyap sekejap, lalu ‘ting’'),
 ('Hari ini', '45.7–48.9 s', 'frame-17-at-47.3s.png', 'Hari ni, Porta de Santiago jadi tempat orang bergambar.', 'GAMBAR SEBENAR Porta de Santiago hari ini.', 'burung, bandar'),
 ('Pintu terakhir', '48.9–52.5 s', 'frame-18-at-50.5s.png', 'Bila korang tengok pintu ni, korang rasa bangga sebab ia sejarah…', 'Flow 6: kamera mendekati pintu waktu senja.', 'pad sayu'),
 ('BANGGA atau SEDIH?', '52.5–56 s', 'frame-19-at-54.6s.png', '…atau sedih sebab ia tanda kita pernah dijajah? Komen!', 'Gambar sebenar ±1905, kad A ‘BANGGA 🏛️’ / B ‘SEDIH 💔’.', 'dua hentakan lembut'),
 ('Penutup siri', '56–60 s', 'frame-20-at-57.2s.png', 'Negeri mana kita patut bongkar lepas ni?', 'Peta Malaysia (Melaka merah), negeri berkelip, CTA, zum keluar.', '‘ping’, whoosh'),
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
