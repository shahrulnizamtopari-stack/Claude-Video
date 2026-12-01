#!/usr/bin/env python3
"""Builds the storyboard page (self-contained HTML, stills embedded) for this project."""
import base64, io, os, sys, html
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ST = os.path.join(ROOT, "boards", "stills")
SEGS = [
 ("Hook", "0–4 s", "frame-00-at-3s.png", "Korang tahu tak… ada satu masjid di Negeri Sembilan…", "Satelit dari angkasa menjunam ke Negeri Sembilan.", "dengung angkasa, whoosh"),
 ("RM100 JUTA", "4–7.6 s", "frame-01-at-5.2s.png", "…yang nilainya kira-kira RM100 JUTA… dan ia dihadiahkan oleh SEORANG lelaki?!", "Negeri Sembilan menyala, kaunter hijau RM0 → RM100 JUTA, baris ‘hadiah SEORANG lelaki’.", "tik kiraan, ‘ting’ + hentakan"),
 ("Masjid Sri Sendayan", "7.6–11 s", "frame-02-at-8.6s.png", "Namanya Masjid Sri Sendayan, di Seremban.", "Satelit condong menjunam terus ke bumbung SEBENAR masjid. Tajuk besar.", "pad lembut, ‘ting’"),
 ("Penderma (wakaf)", "11–14.3 s", "frame-03-at-12.4s.png", "Masjid ni diwakafkan oleh Tan Sri Abdul Rashid Hussain, pengasas RHB Bank.", "Pin cincin berdenyut atas masjid, kad WAKAF · Tan Sri Abdul Rashid Hussain · pengasas RHB Bank.", "‘ping’, cop lembut"),
 ("2015 → 2019", "14.3–20.6 s", "frame-04-at-17.5s.png", "Mula dibina tahun 2015, dan dibuka pada 20 September, 2019.", "Flow 1: masjid ‘naik’ dari rangka sampai siap waktu senja. Garis masa 2015 → 2019.", "angin, bunyi binaan lembut, riser"),
 ("5,000 jemaah", "20.6–23.6 s", "frame-05-at-22s.png", "Ia boleh memuatkan 5,000 jemaah…", "Flow 2: jemaah bersolat. Kaunter 0 → 5,000.", "tik kiraan, pad"),
 ("4.5 ha · 2 menara · 4 kubah", "23.6–27.2 s", "frame-06-at-25.6s.png", "…atas tanah seluas 4.5 hektar. Ada 2 menara… dan 4 kubah.", "GAMBAR SEBENAR menara (latar kabur), tiga kad muncul satu-satu.", "tiga ‘ping’"),
 ("Kubah", "27.2–28.8 s", "frame-07-at-28s.png", "Bahagian dalam kubah…", "Flow 3: kamera mendongak ke kubah dan candelier.", "riser"),
 ("Emas 24K", "28.8–30.8 s", "frame-08-at-29.8s.png", "…utamanya, dicat emas 24 karat.", "GAMBAR SEBENAR kubah emas, teks ‘24K’ berkilat emas.", "dua ‘ting’ kristal"),
 ("5 penjuru dunia", "30.8–36.3 s", "frame-09-at-33.8s.png", "Senibinanya pula gabungan gaya Abbasiyah dan Mamluk, dengan sentuhan Uthmaniyah, Mesir, Maghribi… malah unsur Cina.", "Glob: garisan emas dari Fes, Kaherah, Istanbul, Baghdad dan China bertemu di Sendayan.", "whoosh glob, 5 ‘ping’"),
 ("Terbesar di N9", "36.3–41.5 s", "frame-10-at-39s.png", "Hari ni, ia masjid terbesar di Negeri Sembilan, dan antara yang tercantik di Malaysia.", "GAMBAR SEBENAR pemandangan luar, lencana ‘#1 TERBESAR di Negeri Sembilan’ + ‘antara TERCANTIK di Malaysia’.", "hentakan, burung"),
 ("Wakaf kedua", "41.5–46 s", "frame-11-at-43s.png", "Dan ini bukan masjid pertama yang dia wakafkan.", "Satelit dua masjid, garisan emas Sri Sendayan → Masjid Hussain.", "whoosh, ‘ping’"),
 ("Masjid Hussain", "46–50.3 s", "frame-12-at-48s.png", "Sebelum ni, dia dah bina Masjid Hussain di Seremban 2, bernilai RM22 juta.", "Kad dengan GAMBAR SEBENAR Masjid Hussain · Seremban 2 · ±RM22.6 juta (2012).", "‘ting’"),
 ("Pernah solat sini?", "50.3–53.6 s", "frame-13-at-52.4s.png", "Orang Negeri Sembilan, korang dah pernah solat di sini?", "GAMBAR SEBENAR dewan solat, kad A ‘DAH PERNAH 🙌’ / B ‘BELUM LAGI 😅’.", "dua hentakan lembut"),
 ("Penutup siri", "53.6–60 s", "frame-14-at-56s.png", "Negeri mana kita patut bongkar lepas ni?", "Peta Malaysia (N9 merah), negeri berkelip, CTA, zum keluar.", "‘ping’, whoosh"),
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
