#!/usr/bin/env python3
"""Storyboard: boards/contact-sheet.jpg and a self-contained phone page (argv[1])."""
import base64, glob, html, io, os, re, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEGS = [
 ("Hook", "0–3 s", "Tajuk pada frame 0. Watak 2D 'aku' sengih, angkat surat resign; surat bergoyang, bunyi 'swoosh'.", "Bayangkan korang hantar surat resign."),
 ("Ditolak, Istana call", "3–7 s", "Cop merah DITOLAK menghentak surat (skrin goyang). Watak terkejut; skrin telefon 'ISTANA memanggil…' bergetar masuk dari kanan dengan bunyi deringan.", "Bos tak terima. Lepas tu… Raja sendiri panggil, suruh masuk kerja balik."),
 ("Anthony Loke", "7–10 s", "Potret Loke zum perlahan. Nama menghentak, cip 'Setiausaha Agung DAP'.", "Ha, benda ni betul-betul jadi. Kat Anthony Loke."),
 ("Recap", "10–18 s", "Satelit Langgak Duta dari video Najib, bulatan merah berpusing. Kad Loke masuk dari bawah dengan petikan sebab dia letak jawatan.", "Recap kejap. September lepas, Najib dapat tahanan rumah. Loke terus hantar surat letak jawatan. Kata dia, keputusan tu boleh hantar mesej salah kat generasi akan datang."),
 ("RM50 juta, kerusi kosong", "18–23 s", "Cop DIBAYAR menghentak (callback video Najib). Kerusi menteri 2D berpusing perlahan, kosong.", "Awal November, denda RM50 juta Najib dah dibayar. Najib balik rumah. Loke pun keluar."),
 ("Plot twist", "23–29 s", "'PLOT TWIST' masuk dengan glitch RGB dan bunyi rekod tersangkut. Tiga baris masuk satu-satu ikut suara.", "Tapi plot twist. Anwar tak terima pun surat tu. Loke disuruh cuti. Kementerian, PM jaga sendiri."),
 ("Titah", "29–35 s", "Istana waktu malam, zum perlahan. 'SAMBUNG TUGAS' menghentak; kad titah taip masuk.", "Dua Disember. Loke dipanggil ke Istana. Agong titah: sambung tugas. Banyak lagi kerja tak siap."),
 ("Gaji ke pendidikan", "35–43 s", "Slip gaji terbang ke kanan, anak panah dilukis, kad PENDIDIKAN menyala kuning, duit syiling 2D jatuh ke dalam buku.", "DAP pun bermesyuarat. Keputusan: Loke balik. Tapi dengan satu syarat dari dia sendiri. Gaji dan elaun menteri, semua diderma untuk pendidikan. Sampai habis penggal."),
 ("Peta: masuk ofis", "43–47 s", "Peta satelit KL ke Putrajaya, garisan kuning putus-putus dilukis dari KL ke Kementerian Pengangkutan, pin merah berdenyut.", "Lapan Disember, lepas sebulan cuti, Loke masuk ofis kat Putrajaya."),
 ("Tak ada penyesalan", "47–54 s", "Potret Loke lebih dekat. Petikan besar menghentak perkataan demi perkataan; cip kritik muncul.", "Soalan semua orang: menyesal tak? Jawapan dia: 'Tak ada penyesalan.' Dia tahu akan kena kritik. Kata dia, apa pun keputusan, tetap kena kritik."),
 ("Gentle x3, hero drama", "54–60 s", "Tiga cop RESIGN ✓ BALIK ✓ DERMA ✓ menghentak ikut ritma ayat. Lepas tu TV drama 'pukul 7' turun, muzik dramatik pendek.", "Resign pun gentle. Balik pun gentle. Gaji menteri pun derma. Ni bukan menteri dah, ni hero drama pukul tujuh."),
 ("Bukan cable", "60–63 s", "Watak 2D angkat tangan, berpeluh, cop BUKAN CABLE DAP menghentak; tulisan HAHAHA melambung.", "Eh eh, aku bukan cable DAP ya. Hahaha."),
 ("Komen", "63–67 s", "Dua butang GENTLE vs U-TURN masuk dari arah bertentangan, cip 'Komen bawah · jangan gaduh' melantun.", "Okay, korang rasa? Gentle, ke U-turn? Komen bawah, jangan gaduh."),
]
NOTES = [
 "Masa dalam storyboard ni anggaran. Masa sebenar ikut VO korang (190 perkataan, agak-agak 70–80 s). Kalau terlalu panjang, baris 'Kementerian, PM jaga sendiri' dan 'Dia tahu akan kena kritik' dibuang dulu.",
 "Watak 2D tu 'aku' pencerita, orang pejabat generik. Bukan karikatur Loke atau sesiapa.",
 "Gambar Loke cuma satu yang berlesen bebas (Wikimedia, CC BY-SA), jadi babak 3, 10 dan 11 guna gambar sama dengan potongan berbeza.",
 "Gambar Istana ialah Istana Negara (Jalan Tuanku Abdul Halim). Pertemuan sebenar di Istana Bukit Tunku, jadi skrin tak tulis nama istana.",
 "Pin peta tunjuk kawasan KL dan Putrajaya, bukan bangunan tepat.",
 "Ayat ending ditukar sikit untuk ketepatan: 'Gaji menteri pun derma' (bukan 'gaji pun tak ambik', sebab yang diderma ialah gaji dan elaun menteri).",
 "Kredit gambar dan peta kekal kecil pada skrin sebab lesen perlukannya.",
]
fs = sorted(glob.glob(os.path.join(ROOT, "boards", "stills", "frame-*.png")))
assert len(fs) == len(SEGS), len(fs)
W, H, P, C = 360, 640, 12, 5
R = (len(fs) + C - 1) // C
sheet = Image.new("RGB", (C * W + (C + 1) * P, R * H + (R + 1) * P), (10, 14, 24))
for i, f in enumerate(fs):
    sheet.paste(Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS), (P + (i % C) * (W + P), P + (i // C) * (H + P)))
sheet.save(os.path.join(ROOT, "boards", "contact-sheet.jpg"), quality=86)
def b64(p):
    im = Image.open(p).convert("RGB").resize((450, 800), Image.LANCZOS); b = io.BytesIO(); im.save(b, "JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
if len(sys.argv) > 1:
    vo = open(os.path.join(ROOT, "SCRIPT.md")).read().split("## Versi VO (satu perenggan, untuk ElevenLabs)")[1].split("## Babak")[0]
    paras = [" ".join(p.split()) for p in re.split(r"\n\s*\n", vo) if p.strip()]
    script = '<section class="script"><h3>Skrip penuh</h3>' + "".join(f"<p>{html.escape(p)}</p>" for p in paras) + "</section>"
    cards = "".join(f'''<article><img src="{b64(f)}" alt="Still babak {i+1}: {html.escape(s[0])}">
<div><p class="t">{i+1} · {s[1]}</p><h2>{html.escape(s[0])}</h2><p>{html.escape(s[2])}</p><p class="vo">{html.escape(s[3])}</p></div></article>''' for i, (f, s) in enumerate(zip(fs, SEGS)))
    notes = "".join(f"<li>{html.escape(n)}</li>" for n in NOTES)
    doc = open(os.path.join(ROOT, "tools", "board_template.html")).read().replace("{{SCRIPT}}", script).replace("{{CARDS}}", cards).replace("{{NOTES}}", notes)
    open(sys.argv[1], "w").write(doc); print("page", os.path.getsize(sys.argv[1]) // 1024, "KB")
