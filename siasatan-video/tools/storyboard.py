"""Storyboard for "Siasat Diri Sendiri?" in the MERAH BIRU look. Frames are authored at 1080x1920 and shown at 0.375.
python3 tools/storyboard.py  -> boards/storyboard.html (render: node boards/shot.cjs boards/storyboard.html boards/storyboard.png 1.6)"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLUE, BLUE2, RED, WHITE, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"
PHOTOS = {n for n in ("eisenkot", "netanyahu") if os.path.exists(f"{ROOT}/assets/photos/{n}-sq.jpg")}

CSS = r"""
:root{--blue:#2f6bff;--blue2:#5b8cff;--red:#e5484d;--ink:#eef0ff;--dim:#8a93ad;--dim2:#5b6582}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0a0d16;font-family:Inter,sans-serif;color:var(--ink);padding:40px;width:2245px}
h1{font-weight:900;font-size:34px;letter-spacing:-.5px}
.sub{color:#8b96a3;margin:6px 0 28px;font-size:15px;line-height:1.55;max-width:2100px}
.grid{display:grid;grid-template-columns:repeat(5,405px);gap:36px 32px}
.no{font:700 13px "DejaVu Sans Mono";color:#8b96a3;margin:12px 0 4px}
.vo{font-size:14px;line-height:1.45;color:#d6dde4}.fx{font-size:12px;line-height:1.4;color:#7f8b98;margin-top:5px}
.wrap{width:405px;height:720px;overflow:hidden;border-radius:6px;position:relative}
.f{width:1080px;height:1920px;transform:scale(.375);transform-origin:0 0;position:absolute;left:0;top:0;overflow:hidden;
  background:radial-gradient(ellipse 120% 60% at 50% 0%,#0f1a3a 0,#070a14 50%,#030407 100%)}
.f::before{content:"";position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.03) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.03) 2px,transparent 2px);background-size:54px 54px}
.blob{position:absolute;border-radius:50%}
.top{position:absolute;left:60px;top:222px;font:900 28px/1 Inter;letter-spacing:5px;color:var(--dim)}
.top i{display:inline-block;width:14px;height:14px;border-radius:50%;background:var(--red);margin-right:14px;vertical-align:3px}
.clock{position:absolute;right:60px;top:208px;font:900 26px Inter;line-height:1;letter-spacing:3px;color:#fff;padding:14px 24px;border-radius:60px}
.kick{position:absolute;left:0;right:0;top:318px;text-align:center;font:900 28px Inter;line-height:1;letter-spacing:9px;color:var(--dim)}
.c{position:absolute;left:0;right:0;text-align:center}
.big{font:900 200px Inter;line-height:.9;letter-spacing:-6px}
.pill{display:inline-block;font:900 30px Inter;line-height:1;letter-spacing:3px;color:#fff;padding:20px 36px;border-radius:80px}
.pb{background:var(--blue);box-shadow:0 0 50px rgba(47,107,255,.55)}.pr{background:var(--red);box-shadow:0 0 50px rgba(229,72,77,.5)}
.pw{background:#fff;color:#0a0f1f;box-shadow:0 0 40px rgba(255,255,255,.3)}
.glass{position:absolute;background:rgba(14,18,32,.82);border:2px solid rgba(255,255,255,.09);border-radius:32px;box-shadow:0 24px 70px rgba(0,0,0,.45)}
.cap{position:absolute;left:40px;right:40px;top:1452px;text-align:center;font:700 50px Inter;line-height:1.2;color:rgba(255,255,255,.36);text-shadow:0 4px 20px rgba(0,0,0,.8)}
.cap b{color:#fff;font-weight:700}.cap .k{color:var(--blue2)}.cap .r{color:var(--red)}
.por{position:absolute;border-radius:50%;overflow:hidden;background:#1d2948}
.por img{width:100%;height:100%;object-fit:cover;filter:grayscale(1) contrast(1.08) brightness(1.05)}
.por .tint{position:absolute;inset:0;mix-blend-mode:multiply}
"""

def portrait(name, x, y, size, ring=BLUE, tint=None, glow=True, x_mark=False):
    img = (f'<img src="../assets/photos/{name}-sq.jpg">' if name in PHOTOS else
           f'<svg viewBox="0 0 100 100" width="100%" height="100%"><rect width="100" height="100" fill="#1d2948"/>'
           f'<circle cx="50" cy="40" r="19" fill="#33456f"/><path d="M12 100c4-26 18-36 38-36s34 10 38 36" fill="#33456f"/></svg>')
    t = f'<div class="tint" style="background:{tint}"></div>' if tint else ""
    sh = f"box-shadow:0 0 0 {max(4, size // 40)}px {ring}" + (f",0 0 {size // 3}px {ring}88" if glow else "")
    xm = (f'<svg style="position:absolute;left:{x}px;top:{y}px" width="{size}" height="{size}" viewBox="0 0 100 100">'
          f'<path d="M24 24L76 76M76 24L24 76" stroke="{RED}" stroke-width="9" stroke-linecap="round"/></svg>') if x_mark else ""
    return f'<div class="por" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;{sh}">{img}{t}</div>{xm}'


def top(red=False):
    st = ("background:rgba(229,72,77,.18);border:2px solid rgba(229,72,77,.7)" if red else
          "background:rgba(47,107,255,.16);border:2px solid rgba(91,140,255,.6)")
    txt = "● SKOP SEJAK 2014" if red else "● HARI KE-4"
    return f'<div class="top"><i></i>ISRAEL 2026 · ISU SEMASA</div><div class="clock" style="{st}">{txt}</div>'

def blob(col, x, y, r, a=.55):
    return f'<div class="blob" style="left:{x-r}px;top:{y-r}px;width:{2*r}px;height:{2*r}px;background:radial-gradient(circle,{col} 0,transparent 68%);opacity:{a}"></div>'

def kick(t, y=318): return f'<div class="kick" style="top:{y}px">{t}</div>'
def cap(h): return f'<div class="cap">{h}</div>'
def pill(t, cls="pw", extra=""): return f'<span class="pill {cls}" style="{extra}">{t}</span>'

F = []
def frame(no, t, title, vo, fx, body):
    F.append((no, t, title, vo, fx, body))

# 01 HOOK
frame("01", "0:00–0:06", "HOOK", "“Baru empat hari jadi Perdana Menteri Israel… dan dia dah lulus satu siasatan yang mungkin kena pada diri dia sendiri.”",
      "Frame 0 terus guna sebagai thumbnail (tiada fade). Potret Eisenkot, cincin biru menyala. Pill ‘PM BAHARU’ pop. "
      "Pada ‘diri dia sendiri’ anak panah biru melengkung balik ke potret, blob merah masuk dari bawah.",
      blob(BLUE, 540, 640, 520) + blob(RED, 540, 1250, 380, .35) + top() + kick("PERDANA MENTERI ISRAEL · BAHARU") +
      portrait("eisenkot", 310, 420, 460) +
      f'<svg style="position:absolute;left:770px;top:470px" width="230" height="330" viewBox="0 0 230 330"><path d="M40 300 C200 260 230 80 90 30" fill="none" stroke="{BLUE2}" stroke-width="14" stroke-linecap="round" stroke-dasharray="34 22"/><path d="M130 14L86 28L112 66" fill="none" stroke="{BLUE2}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/></svg>'
      f'<div class="c" style="top:960px">{pill("PM BAHARU", "pw", "font-size:44px;padding:24px 48px")}</div>'
      f'<div class="c" style="top:1090px">{pill("SIASAT DIRI SENDIRI?", "pr")}</div>' +
      cap("<b>mungkin kena pada</b> <span class='r'>diri dia sendiri.</span>"))

# 02 58-50
frame("02", "0:06–0:12", "58 LAWAN 50", "“Gadi Eisenkot. Sepuluh Disember lalu, dia tumbangkan Netanyahu. Lima puluh lapan, lawan lima puluh.”",
      "Dua potret kecil kiri-kanan (Eisenkot cincin biru, Netanyahu cincin merah). Dua bar naik dari bawah ikut sebutan "
      "nombor, ‘58’ dan ‘50’ mengira (bunyi ching). Netanyahu jadi pudar sikit bila ‘tumbangkan’.",
      blob(BLUE, 300, 700, 420) + blob(RED, 800, 800, 360, .35) + top() + kick("UNDI PERCAYA · KNESSET · 10 DIS") +
      portrait("eisenkot", 150, 420, 240) + portrait("netanyahu", 690, 420, 240, ring=RED, glow=False) +
      f'<div style="position:absolute;left:90px;width:360px;text-align:center;top:690px;font:900 34px Inter;letter-spacing:3px">EISENKOT</div>'
      f'<div style="position:absolute;left:630px;width:360px;text-align:center;top:690px;font:900 34px Inter;letter-spacing:3px;color:{DIM}">NETANYAHU</div>'
      f'<div style="position:absolute;left:180px;top:800px;width:180px;height:330px;border-radius:18px 18px 0 0;background:{BLUE};box-shadow:0 0 60px rgba(47,107,255,.5)"></div>'
      f'<div style="position:absolute;left:720px;top:845px;width:180px;height:285px;border-radius:18px 18px 0 0;background:{RED};opacity:.85"></div>'
      '<div style="position:absolute;left:90px;width:360px;text-align:center;top:860px;font:900 130px Inter;line-height:1;letter-spacing:-4px">58</div>'
      '<div style="position:absolute;left:630px;width:360px;text-align:center;top:900px;font:900 130px Inter;line-height:1;letter-spacing:-4px">50</div>'
      f'<div class="c" style="top:1180px">{pill("PM KE-15 ISRAEL", "pb")}</div>' +
      cap("<span class='k'>Lima puluh lapan,</span> <b>lawan</b> <span class='r'>lima puluh.</span>"))

# 03 KABINET LULUS
frame("03", "0:12–0:19", "KABINET LULUS", "“Hari ni, kabinet dia lulus sebulat suara: siasatan negara ke atas kegagalan keselamatan tujuh Oktober.”",
      "Kad kaca naik dari bawah. Tajuk ‘SURUHANJAYA SIASATAN NEGARA’ ditaip. ‘7.10’ besar pop pada ‘tujuh Oktober’. "
      "Pill biru ‘LULUS · SEBULAT SUARA’ hentak masuk (scale 1.6 → 1, bunyi pop + hit).",
      blob(BLUE, 540, 760, 500) + top() + kick("KABINET ISRAEL · 14 DIS 2026") +
      '<div class="glass" style="left:90px;top:420px;width:900px;height:690px"></div>'
      f'<div class="c" style="top:480px;font:900 30px Inter;letter-spacing:7px;color:{DIM}">SURUHANJAYA SIASATAN NEGARA</div>'
      f'<div class="c" style="top:560px;font:900 54px Inter;line-height:1.1">KEGAGALAN<br>KESELAMATAN</div>'
      '<div class="c big" style="top:720px">7.10</div>'
      f'<div class="c" style="top:910px;font:700 40px Inter;color:{DIM}">2023</div>'
      f'<div class="c" style="top:1180px">{pill("LULUS · SEBULAT SUARA", "pb", "font-size:36px;padding:24px 44px")}</div>' +
      cap("<b>kabinet dia lulus</b> <span class='k'>sebulat suara:</span>"))

# 04 SKOP 2014
frame("04", "0:19–0:23", "SKOP: 2014", "“Tapi skop dia, bermula dari tahun dua ribu empat belas.”",
      "Nombor besar mengira MUNDUR 2023 → 2014 (tik setiap tahun), warna biru → merah. Pill atas kanan bertukar merah "
      "‘● SKOP SEJAK 2014’ dan kekal sampai habis. Pill putih ‘SEMBILAN TAHUN KE BELAKANG’.",
      blob(RED, 540, 720, 480, .5) + top(red=True) + kick("SKOP SIASATAN · BERMULA") +
      f'<div class="c" style="top:470px;font:900 60px Inter;color:{DIM2};letter-spacing:-1px"><s>2023</s></div>'
      f'<div class="c big" style="top:600px;color:{RED};font-size:260px;text-shadow:0 0 80px rgba(229,72,77,.45)">2014</div>'
      f'<div class="c" style="top:900px">{pill("SEMBILAN TAHUN KE BELAKANG", "pw")}</div>' +
      cap("<b>bermula dari tahun</b> <span class='r'>2014.</span>"))

# 05 DIA SENDIRI
bars = ""
for i, yr in enumerate(range(2014, 2024)):
    on = 2015 <= yr <= 2019
    x = 95 + i * 92
    h = 300 if on else 170
    col = BLUE if on else "#1d2948"
    glow = "box-shadow:0 0 40px rgba(47,107,255,.5);" if on else ""
    bars += (f'<div style="position:absolute;left:{x}px;top:{1090-h}px;width:70px;height:{h}px;border-radius:12px 12px 0 0;background:{col};{glow}"></div>'
             f'<div style="position:absolute;left:{x-15}px;width:100px;text-align:center;top:1110px;font:900 24px Inter;color:{WHITE if on else DIM2}">{str(yr)[2:] if i not in (0, 9) else yr}</div>')
frame("05", "0:23–0:32", "DIA SENDIRI", "“Dan dari dua ribu lima belas sampai dua ribu sembilan belas… ketua tentera Israel ialah… Eisenkot sendiri.”",
      "10 bar tahun naik satu-satu (tik). Pada ‘2015 sampai 2019’ lima bar tu naik tinggi dan menyala biru. Jeda pada "
      "‘ialah…’, lalu potret Eisenkot pop atas bar (bunyi hit) dan pill merah ‘DIA SENDIRI’ hentak.",
      blob(BLUE, 470, 800, 460) + top(red=True) + kick("KETUA TENTERA ISRAEL (IDF)") +
      portrait("eisenkot", 380, 410, 240) +
      f'<div class="c" style="top:680px">{pill("DIA SENDIRI", "pr")}</div>' + bars +
      f'<div style="position:absolute;left:187px;width:430px;text-align:center;top:1170px;font:900 28px Inter;letter-spacing:5px;color:{BLUE2}">FEB 2015 – JAN 2019</div>' +
      cap("<b>ialah…</b> <span class='k'>Eisenkot sendiri.</span>"))

# 06 SAKSI
frame("06", "0:32–0:36", "DUA-DUA SAKSI", "“Maksudnya, dia dan Netanyahu, dua-dua boleh dipanggil beri keterangan.”",
      "Dua potret besar sebelah-menyebelah (biru, merah), pill putih ‘SAKSI?’ pop di bawah setiap satu ikut sebutan nama. "
      "Garis putus menyambung kedua-dua ke kad kaca kecil ‘SURUHANJAYA’ di bawah.",
      blob(BLUE, 280, 700, 400) + blob(RED, 800, 700, 400, .45) + top(red=True) + kick("BOLEH DIPANGGIL BERI KETERANGAN") +
      portrait("eisenkot", 90, 460, 400) + portrait("netanyahu", 590, 460, 400, ring=RED) +
      f'<div style="position:absolute;left:90px;width:400px;text-align:center;top:910px">{pill("SAKSI?", "pw")}</div>'
      f'<div style="position:absolute;left:590px;width:400px;text-align:center;top:910px">{pill("SAKSI?", "pw")}</div>'
      f'<svg style="position:absolute;left:0;top:990px" width="1080" height="160"><path d="M290 10 C290 90 540 60 540 140 M790 10 C790 90 540 60 540 140" fill="none" stroke="{DIM2}" stroke-width="5" stroke-dasharray="16 12"/></svg>'
      f'<div class="c" style="top:1150px"><span class="pill" style="background:rgba(14,18,32,.9);border:2px solid rgba(255,255,255,.15);font-size:26px">SURUHANJAYA SIASATAN</span></div>' +
      cap("<span class='k'>dia</span> <b>dan</b> <span class='r'>Netanyahu,</span> <b>dua-dua</b>"))

# 07 LIKUD
frame("07", "0:36–0:45", "LIKUD: BERAT SEBELAH", "“Likud pula dakwa siasatan ni berat sebelah, sebab panelnya dilantik Ketua Hakim. Itu dakwaan mereka, belum dibuktikan.”",
      "Kad petikan kaca masuk, “ biru, ‘berat sebelah’ disapu merah. Baris kecil ‘KETUA HAKIM → LANTIK PANEL’. "
      "Pada ‘Itu dakwaan mereka’ pill putih ‘DAKWAAN · BELUM DIBUKTIKAN’ pop (bunyi pop lembut, bukan hit).",
      blob(RED, 540, 760, 480, .5) + top(red=True) + kick("PARTI LIKUD · NETANYAHU") +
      portrait("netanyahu", 420, 400, 240, ring=RED, glow=False) +
      '<div class="glass" style="left:80px;top:720px;width:920px;height:330px"></div>'
      f'<div style="position:absolute;left:130px;top:740px;font:900 150px Inter;color:{BLUE};line-height:1">“</div>'
      f'<div class="c" style="top:820px;font:900 86px Inter;letter-spacing:-2px">siasatan ni <span style="color:{RED}">berat<br>sebelah</span></div>'
      f'<div class="c" style="top:1080px;font:900 28px Inter;letter-spacing:6px;color:{DIM}">KETUA HAKIM → LANTIK PANEL</div>'
      f'<div class="c" style="top:1170px">{pill("DAKWAAN · BELUM DIBUKTIKAN", "pw")}</div>' +
      cap("<b>Itu dakwaan mereka,</b> <span class='r'>belum dibuktikan.</span>"))

# 08 DULU DITOLAK
rows = ""
for i, (yr, ok) in enumerate([("2023", 0), ("2024", 0), ("2025", 0), ("2026", 1)]):
    y = 430 + i * 175
    bd = "border-color:rgba(91,140,255,.7);box-shadow:0 0 60px rgba(47,107,255,.3)" if ok else ""
    rows += (f'<div class="glass" style="left:90px;top:{y}px;width:900px;height:145px;{bd}"></div>'
             f'<div style="position:absolute;left:140px;top:{y+38}px;font:900 64px Inter;line-height:1;color:{WHITE if ok else DIM}">{yr}</div>'
             f'<div style="position:absolute;left:330px;top:{y+56}px;font:700 30px Inter;color:{DIM}">siasatan negara</div>'
             f'<div style="position:absolute;right:140px;top:{y+38}px">{pill("LULUS" if ok else "DITOLAK", "pb" if ok else "pr")}</div>')
frame("08", "0:45–0:52", "KERAJAAN BERTUKAR", "“Lebih tiga tahun, kerajaan Netanyahu tolak siasatan macam ni. Kerajaan bertukar… arah pun bertukar.”",
      "Tiga baris kaca slide dari kiri (x −120), pill merah ‘DITOLAK’ hentak satu-satu (tik-tik-tik). Jeda. Baris 2026 "
      "masuk dengan sempadan biru menyala, pill biru ‘LULUS’ (bunyi ding). Blob bertukar merah → biru.",
      blob(BLUE, 540, 1050, 460) + blob(RED, 540, 520, 380, .4) + top(red=True) + kick("SIASATAN NEGARA · 7 OKTOBER") + rows +
      cap("<b>Kerajaan bertukar…</b> <span class='k'>arah pun bertukar.</span>"))

# 09 ENDING A/B
frame("09", "0:52–1:00", "ENDING: PILIH", "“Laporan awal dijangka setahun lagi. Persoalannya: siasatan ni akan bongkar kegagalan Netanyahu… atau Eisenkot sendiri?”",
      "Pill kecil ‘LAPORAN AWAL · DIS 2027’ di atas. Kad A merah (Netanyahu) masuk pada ‘Netanyahu’, kad B biru (Eisenkot) pada "
      "‘Eisenkot sendiri’. Akhir: pill putih ‘KAU RASA A ATAU B? KOMEN ↓’ (teks sahaja, tiada dalam VO).",
      blob(RED, 300, 600, 440, .5) + blob(BLUE, 800, 1000, 440, .5) + top(red=True) + kick("LAPORAN AWAL · DIS 2027") +
      f'<div class="glass" style="left:60px;top:400px;width:960px;height:320px;border-color:rgba(229,72,77,.7);box-shadow:0 0 70px rgba(229,72,77,.3)"></div>'
      f'<div style="position:absolute;left:110px;top:500px;width:110px;height:110px;border-radius:50%;background:{RED};box-shadow:0 0 0 5px #fff;font:900 60px/110px Inter;text-align:center">A</div>'
      '<div style="position:absolute;left:260px;top:470px;font:900 64px Inter;line-height:1.05;letter-spacing:-1px">ZAMAN<br>NETANYAHU?</div>' +
      portrait("netanyahu", 790, 450, 200, ring=RED, glow=False) +
      f'<div class="glass" style="left:60px;top:760px;width:960px;height:320px;border-color:rgba(91,140,255,.7);box-shadow:0 0 70px rgba(47,107,255,.3)"></div>'
      f'<div style="position:absolute;left:110px;top:860px;width:110px;height:110px;border-radius:50%;background:{BLUE};box-shadow:0 0 0 5px #fff;font:900 60px/110px Inter;text-align:center">B</div>'
      '<div style="position:absolute;left:260px;top:830px;font:900 64px Inter;line-height:1.05;letter-spacing:-1px">EISENKOT<br>SENDIRI?</div>' +
      portrait("eisenkot", 790, 810, 200, glow=False) +
      f'<div class="c" style="top:1200px">{pill("KAU RASA A ATAU B? KOMEN ↓", "pw")}</div>' +
      cap("<b>kegagalan</b> <span class='r'>Netanyahu…</span> <b>atau</b> <span class='k'>Eisenkot?</span>"))

cells = "".join(
    f'<div class="cell"><div class="wrap"><div class="f">{b}</div></div><div class="no">{no} · {t} · {ti}</div>'
    f'<div class="vo">{vo}</div><div class="fx">{fx}</div></div>' for no, t, ti, vo, fx, b in F)
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<h1>STORYBOARD v1: "Siasat Diri Sendiri?" · style MERAH BIRU</h1>
<div class="sub">Ikut rupa video <b>SARA / Bersatu</b> (merah biru explainer): latar hitam cahaya biru, grid halus, <b>biru, merah, hitam, putih sahaja</b>, kad kaca, pill, satu nombor besar setiap babak, kapsyen satu baris di tengah bawah. 1080×1920 · ±55 s (masa sebenar ikut VO).<br>
<b>Untuk topik ni:</b> <span style="color:#5b8cff">biru = Eisenkot / kerajaan baharu / siasatan</span>, <span style="color:#e5484d">merah = Netanyahu / Likud / bantahan</span> · potret hitam-putih dalam bulatan (Eisenkot siluet dulu, foto belum dapat) · pill atas kanan ‘● HARI KE-4’ bertukar merah ‘● SKOP SEJAK 2014’ di babak 4 · ending: pilih A/B dan komen.</div>
<div class="grid">{cells}</div></body></html>"""
open(f"{ROOT}/boards/storyboard.html", "w").write(html)
print("ok", len(F), "frames")
