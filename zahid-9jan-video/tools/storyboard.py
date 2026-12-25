"""Storyboard "Drag Masa?" (MERAH BIRU). python3 tools/storyboard.py, then node boards/shot.cjs boards/storyboard.html boards/storyboard.png"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(f"{ROOT}/../bersatu-video/tools/storyboard.py").read()
CSS = re.search(r'CSS = r"""(.*?)"""', src, re.S).group(1) + """
.q{font:700 52px Inter;line-height:1.28;color:#eef0ff}.src{font:700 28px Inter;line-height:1.3;color:#8a93ad}
.r{color:#e5484d}.b{color:#5b8cff}.day{position:absolute;width:126px;height:126px;border-radius:24px;text-align:center;font:900 44px Inter;line-height:122px;border:2px solid rgba(255,255,255,.1);background:rgba(14,18,32,.82)}
.h{font:900 84px Inter;line-height:1.05;letter-spacing:-2px}"""
def c(y, h): return f'<div class="c" style="top:{y}px">{h}</div>'
def g(x, y, w, h, inner, ex=""): return f'<div class="glass" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;padding:48px;{ex}">{inner}</div>'
def por(x, y, d, col): return f'<div class="por" style="left:{x}px;top:{y}px;width:{d}px;height:{d}px;border:10px solid {col}"><img src="../assets/photos/zahid-cut.png" style="object-position:50% 0"></div>'
def pill(t, k): return f'<span class="pill {k}">{t}</span>'
def tick(x, y, t, col): return f'<div style="position:absolute;left:{x}px;top:{y}px;width:100px;height:100px;border-radius:50%;background:{col};border:4px solid #fff;text-align:center;font:900 54px Inter;line-height:92px">{t}</div>'

days = [24, 25, 26, 27, 28, 29, 30, 31] + list(range(1, 10))
cal = ""
for i, d in enumerate(days):
    x, y = 70 + (i % 6) * 163, 690 + (i // 6) * 150
    st = "background:#2f6bff;color:#fff;" if i == 0 else "background:#e5484d;color:#fff;box-shadow:0 0 50px rgba(229,72,77,.6);" if i == 16 else "color:#8a93ad;"
    cal += f'<div class="day" style="left:{x}px;top:{y}px;{st}">{d}</div>'

F = [
 ("HOOK", 0, 1, por(330, 400, 420, "#e5484d")
  + g(70, 870, 455, 270, '<div class="src">KELUAR</div><div class="h" style="margin-top:22px">1 HARI</div>')
  + g(555, 870, 455, 270, '<div class="src">LEPAS TITAH</div><div class="h r" style="margin-top:22px">16 HARI</div>', "border-color:#e5484d"),
  "<b>Nak keluar, sehari je.</b>", "Nak keluar kerajaan, sehari je. Nak buat keputusan lepas titah Agong? Enam belas hari.",
  "Frame 0 dah boleh jadi thumbnail. Kad 1 HARI hentak, kad 16 HARI kira naik, bunyi hit."),
 ("19 DISEMBER", 0, 0, por(70, 420, 230, "#2f6bff") + '<div style="position:absolute;left:340px;top:480px" class="h">KEKAL</div>'
  + g(70, 710, 940, 390, '<div class="q">“...sehingga akhir penggal. Maknanya <span class="b">sehingga Parlimen dibubarkan.</span>”</div><div class="src" style="margin-top:38px">ZAHID HAMIDI · BERNAMA, 19 DIS 2026</div>'),
  '<b>UMNO</b> <span class="k">kekal</span> sampai Parlimen bubar', "Tengok tarikh ni. Sembilan belas Disember, Zahid kata UMNO kekal sampai Parlimen dibubarkan.",
  "Kad petikan masuk, frasa disapu biru ikut sebutan."),
 ("DUA HARI KEMUDIAN", 1, 0, c(430, pill("21 DISEMBER", "pr")) + c(580, '<div class="big r">KELUAR</div>')
  + '<div style="position:absolute;left:150px;right:150px;top:960px;height:8px;background:linear-gradient(90deg,#2f6bff,#e5484d)"></div>'
  + tick(100, 914, "19", "#2f6bff") + tick(880, 914, "21", "#e5484d") + c(1050, '<div class="src">KEKAL → KELUAR DALAM 2 HARI</div>'),
  '<b>Dua hari lepas tu,</b> keluar', "Dua hari lepas tu, dia umum keluar.",
  "KEKAL dari scene lepas pecah jadi KELUAR. Garis biru bertukar merah."),
 ("24 DISEMBER", 0, 0, '<div class="glass" style="left:70px;top:400px;width:940px;height:420px;overflow:hidden"><img src="../assets/photos/istana.jpg" style="width:100%;height:100%;object-fit:cover;object-position:50% 100%;filter:grayscale(1) brightness(1.25)"></div>'
  + c(880, '<div class="src">TITAH YANG DI-PERTUAN AGONG</div>') + c(940, '<div class="h">Menteri <span class="b">kekal</span><br>dalam pentadbiran</div>') + c(1160, '<div class="src">RUJUKAN: ROYAL PRESS OFFICE · FOTO: AZREEY, CC BY-SA 4.0</div>'),
  '<b>Agong bertitah:</b> menteri kekal', "Dua puluh empat Disember, Agong bertitah: menteri dan timbalan menteri, kekal.",
  "Tenang dan hormat: tiada merah, tiada glitch, guna gambar Istana Negara sahaja."),
 ("PERHIMPUNAN AGUNG KHAS", 1, 0, c(390, '<div class="big r">16</div>') + c(585, '<div class="src">HARI, DARI TITAH KE PERHIMPUNAN</div>') + cal,
  '<b>Bila?</b> <span class="r">Sembilan Januari</span>', "UMNO pula umum perhimpunan agung khas. Bila? Sembilan Januari.",
  "Petak hari menyala satu-satu dengan bunyi tick, nombor naik 0 ke 16, 9 Jan hentak merah."),
 ("KELUAR VS KEKAL", 1, 0, g(70, 400, 940, 210, '<div class="src">NAK KELUAR</div><div class="q" style="margin-top:18px;font-weight:900">Majlis Tertinggi</div>') + tick(850, 455, "✓", "#2f6bff")
  + g(70, 640, 940, 210, '<div class="src">NAK KEKAL</div><div class="q r" style="margin-top:18px;font-weight:900">Tunggu perwakilan</div>', "border-color:#e5484d") + tick(850, 695, "?", "#e5484d")
  + c(910, '<div class="q" style="padding:0 90px;font-size:42px">“Mengapa keputusan majlis tertinggi memadai apabila mahu keluar...”</div><div class="src" style="margin-top:26px">AHMAD ZAHARUDDIN SANI, PENGANALISIS · FMT</div>'),
  '<b>Nak kekal,</b> kena tanya perwakilan', "Masa keluar, cukup Majlis Tertinggi. Bila nak kekal, kena tanya perwakilan pula. Itu soalan penganalisis.",
  "Baris slide dari kiri. ✓ pop dulu, kemudian ? berdenyut merah."),
 ("ORANG LAMA UMNO SENDIRI", 1, 0, g(70, 520, 940, 400, '<div class="src" style="margin-bottom:34px">KATANYA, PERHIMPUNAN KHAS NI</div><div class="q" style="font-size:62px;font-weight:900">Untuk Zahid <span style="background:#e5484d;color:#fff;padding:0 14px">jaga air muka</span></div><div class="src" style="margin-top:50px">PUAD ZARKASHI, BEKAS AHLI MKT UMNO<br>FMT, 24 DIS · TERJEMAHAN DARI “SAVE FACE”</div>'),
  'Untuk <span class="r">jaga air muka</span> Zahid', "Bekas orang kuat UMNO, Puad Zarkashi, lagi pedas. Katanya, ini untuk jaga air muka Zahid.",
  "Sapuan merah kena tepat pada 'air muka'. Zoom punch."),
 ("JAWAPAN UMNO", 0, 0, g(70, 420, 940, 250, '<div class="q" style="font-weight:900;padding-left:130px">Perhimpunan agung = <span class="b">kuasa tertinggi</span> parti</div>') + tick(105, 495, "1", "#2f6bff")
  + g(70, 710, 940, 250, '<div class="q" style="font-weight:900;padding-left:130px">Keputusan nanti <span class="b">selaras dengan titah</span></div>') + tick(105, 785, "2", "#2f6bff")
  + c(1020, '<div class="src">ASYRAF WAJDI DUSUKI, SETIAUSAHA AGUNG UMNO · 24 DIS</div>'),
  '<b>UMNO:</b> selaras dengan titah', "Jawapan UMNO? Perhimpunan agung tu kuasa tertinggi parti, dan keputusan nanti selaras dengan titah.",
  "Warna balik biru. Bahagian adil: hujah UMNO dapat scene sendiri."),
 ("YANG TAK TUNGGU", 0, 0, c(400, '<div class="big b">0</div>') + c(600, '<div class="src">HARI MENUNGGU</div>')
  + g(140, 720, 800, 330, '<div style="text-align:center"><div class="h" style="font-size:72px">JOHARI GHANI</div><div class="src" style="margin:16px 0 34px">NAIB PRESIDEN UMNO</div>' + pill("KEKAL MENTERI", "pb") + '</div>'),
  '<b>Johari Ghani</b> tak tunggu', "Tapi Johari Ghani tak tunggu. Hari yang sama, dia junjung titah. Kekal menteri.",
  "Kaunter jatuh 16 ke 0. Papan nama meja menteri mendarat. Boleh tukar gambar Johari kalau kau hantar."),
 ("PADA KAU?", 1, 1, g(70, 440, 455, 430, '<div class="big b" style="font-size:150px">A</div><div class="q" style="margin-top:44px;font-weight:900">Ikut prosedur</div>', "border-color:#2f6bff")
  + g(555, 440, 455, 430, '<div class="big r" style="font-size:150px">B</div><div class="q" style="margin-top:44px;font-weight:900">Drag<br>masa</div>', "border-color:#e5484d")
  + c(970, pill("A ATAU B? KOMEN ↓", "pw")),
  '<b>Prosedur, atau</b> <span class="r">drag masa?</span>', "Jadi pada kau, ini ikut prosedur, atau drag masa? Komen.",
  "Dua kad berdenyut selang-seli. Soalan, bukan tuduhan."),
]
out = []
for i, (k, red, nok, body, cap, vo, fx) in enumerate(F, 1):
    blob = '<div class="blob" style="left:-300px;top:200px;width:1000px;height:1000px;background:radial-gradient(circle,rgba(47,107,255,.2),transparent 65%)"></div>'
    if red: blob += '<div class="blob" style="left:400px;top:600px;width:1000px;height:1000px;background:radial-gradient(circle,rgba(201,60,69,.26),transparent 65%)"></div>'
    out.append(f'<div><div class="wrap"><div class="f">{blob}<div class="top"><i></i>TOPIK 2026 · ISU SEMASA</div><div class="clock {"pb" if i == 4 else "pr"}">● TUNGGU 9 JAN</div><div class="kick">{"" if i == 1 else k}</div>{body}<div class="cap">{cap}</div></div></div><div class="no">{i:02d} · {k}</div><div class="vo">{vo}</div><div class="fx">{fx}</div></div>')
open(f"{ROOT}/boards/storyboard.html", "w").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><h1>STORYBOARD v1: "Drag Masa?" · style MERAH BIRU</h1><div class="sub">10 scene, lebih kurang 50-55 saat. Fakta setakat 25 Dis 2026. "Drag masa" ditanya sebagai soalan; jawapan UMNO ada di scene 8.</div><div class="grid">{"".join(out)}</div></body></html>')
