"""Storyboard for "ASB 6 Sen" in the MERAH BIRU look. Frames are authored at 1080x1920 and shown at 0.375.
python3 tools/storyboard.py  -> boards/storyboard.html (render: node boards/shot.cjs boards/storyboard.html boards/storyboard.png 1.6)"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLUE, BLUE2, RED, WHITE, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"
PHOTOS = set()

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
    txt = "● BEKU 26–31 DIS" if red else "● 6.00 SEN"
    return f'<div class="top"><i></i>ASB 2026 · DUIT KITA</div><div class="clock" style="{st}">{txt}</div>'

def blob(col, x, y, r, a=.55):
    return f'<div class="blob" style="left:{x-r}px;top:{y-r}px;width:{2*r}px;height:{2*r}px;background:radial-gradient(circle,{col} 0,transparent 68%);opacity:{a}"></div>'

def kick(t, y=318): return f'<div class="kick" style="top:{y}px">{t}</div>'
def cap(h): return f'<div class="cap">{h}</div>'
def pill(t, cls="pw", extra=""): return f'<span class="pill {cls}" style="{extra}">{t}</span>'

F = []
def frame(no, t, title, vo, fx, body):
    F.append((no, t, title, vo, fx, body))


SKIN = "#e6cdb6"
def person(x, y, s=1.0, arm_up=False, mood="happy"):
    mouth = "M-16 -380 Q0 -366 16 -380" if mood == "happy" else "M-16 -372 Q0 -386 16 -372"
    ra = ('<path d="M62 -318 L104 -360" stroke="#2f6bff" stroke-width="32" stroke-linecap="round"/><path d="M104 -360 L150 -386" stroke="%s" stroke-width="22" stroke-linecap="round"/>'
          '<circle cx="154" cy="-390" r="16" fill="%s"/>' % (SKIN, SKIN)) if arm_up else \
         ('<path d="M62 -318 L74 -262" stroke="#2f6bff" stroke-width="32" stroke-linecap="round"/><path d="M74 -262 L78 -200" stroke="%s" stroke-width="22" stroke-linecap="round"/>'
          '<circle cx="78" cy="-194" r="16" fill="%s"/>' % (SKIN, SKIN))
    return (f'<svg style="position:absolute;left:0;top:0;overflow:visible" width="1080" height="1920"><g transform="translate({x},{y}) scale({s})">'
            '<rect x="-40" y="-178" width="32" height="168" rx="14" fill="#1d2948"/><rect x="8" y="-178" width="32" height="168" rx="14" fill="#1d2948"/>'
            '<ellipse cx="-26" cy="-8" rx="28" ry="11" fill="#eef0ff"/><ellipse cx="26" cy="-8" rx="28" ry="11" fill="#eef0ff"/>'
            '<rect x="-64" y="-340" width="128" height="180" rx="38" fill="#2f6bff"/><path d="M-22 -338 L0 -300 L22 -338" fill="#eef0ff"/>'
            f'<rect x="-14" y="-362" width="28" height="30" fill="{SKIN}"/>'
            f'<path d="M-62 -318 L-74 -262" stroke="#2f6bff" stroke-width="32" stroke-linecap="round"/><path d="M-74 -262 L-78 -200" stroke="{SKIN}" stroke-width="22" stroke-linecap="round"/><circle cx="-78" cy="-194" r="16" fill="{SKIN}"/>'
            f'<circle cx="0" cy="-410" r="54" fill="{SKIN}"/><circle cx="-54" cy="-406" r="10" fill="{SKIN}"/><circle cx="54" cy="-406" r="10" fill="{SKIN}"/>'
            '<path d="M-57 -412 C-62 -482 62 -482 57 -412 C46 -446 -10 -456 -57 -412 Z" fill="#0a0f1e"/>'
            '<ellipse cx="-19" cy="-404" rx="6.5" ry="9" fill="#0a0f1e"/><ellipse cx="19" cy="-404" rx="6.5" ry="9" fill="#0a0f1e"/>'
            f'<path d="{mouth}" fill="none" stroke="#0a0f1e" stroke-width="5" stroke-linecap="round"/>' + ra + '</g></svg>')

def glass(x, y, w, h, extra=""): return f'<div class="glass" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{extra}"></div>'
def tick(x, y, s=80): return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{s}px;height:{s}px;border-radius:50%;background:{BLUE};'
                             f'box-shadow:0 0 0 5px #fff,0 0 30px {BLUE};text-align:center;font:900 {s*.58:.0f}px Inter;line-height:{s}px">✓</div>')

# 01 HOOK
frame("01", "0:00–0:05", "HOOK", "“Enam sen seunit. ASB baru umum agihan pendapatan tahun ni, tertinggi dalam tujuh tahun.”",
      "Frame 0 = thumbnail. ‘6.00’ gergasi + ‘SEN’ (sudah ada di frame 0, punch scale). Pill biru ‘SEUNIT · ASB 2026’, "
      "pill putih ‘TERTINGGI DALAM 7 TAHUN’ pop pada ‘tertinggi’. Bunyi duit (coins).",
      blob(BLUE, 540, 700, 520, .7) + top() + kick("AMANAH SAHAM BUMIPUTERA") +
      '<div class="c" style="top:520px;font:900 300px Inter;line-height:1;letter-spacing:-12px;text-shadow:0 0 90px rgba(47,107,255,.6)">6.00</div>'
      '<div class="c" style="top:830px;font:900 96px Inter;line-height:1;letter-spacing:16px">SEN</div>'
      f'<div class="c" style="top:980px">{pill("SEUNIT · ASB 2026", "pb", "font-size:38px;padding:22px 44px")}</div>'
      f'<div class="c" style="top:1110px">{pill("TERTINGGI DALAM 7 TAHUN", "pw")}</div>' +
      cap("<b>tertinggi dalam</b> <span class='k'>tujuh tahun.</span>"))

# 02 BARS
yrs = [(2019, 5.50), (2020, 5.00), (2021, 5.00), (2022, 5.10), (2023, 5.25), (2024, 5.75), (2025, 5.75), (2026, 6.00)]
bars = ""
for i, (yr, v) in enumerate(yrs):
    x = 100 + i * 112; h = (v - 4.0) * 300; on = yr == 2026
    col = BLUE if on else "#1d2948"
    bars += (f'<div style="position:absolute;left:{x}px;top:{1180-h:.0f}px;width:84px;height:{h:.0f}px;border-radius:14px 14px 0 0;background:{col};'
             f'{"box-shadow:0 0 60px rgba(47,107,255,.6)" if on else ""}"></div>'
             f'<div style="position:absolute;left:{x-20}px;width:124px;text-align:center;top:{1180-h-50:.0f}px;font:900 {36 if on else 28}px Inter;line-height:1;color:{"#fff" if on else DIM}">{v:.2f}</div>'
             f'<div style="position:absolute;left:{x-20}px;width:124px;text-align:center;top:1205px;font:900 28px Inter;line-height:1;color:{"#fff" if on else DIM2}">{"2026" if on else str(yr)[2:]}</div>')
frame("02", "0:05–0:08", "NAIK", "“Naik suku sen dari tahun lepas.”",
      "8 bar (sen seunit, termasuk bonus) naik satu-satu dari kiri (tik), bar 2026 naik terakhir dan menyala biru. Pill ‘+0.25 SEN’ pop pada ‘suku sen’.",
      blob(BLUE, 700, 800, 480, .55) + top() + kick("AGIHAN ASB · SEN SEUNIT") + bars +
      f'<div class="c" style="top:390px">{pill("+0.25 SEN", "pb", "font-size:44px;padding:24px 50px")}</div>'
      '<div class="c" style="top:505px;font:700 30px Inter;color:#8a93ad">dari 5.75 sen (2025)</div>' +
      cap("<b>Naik</b> <span class='k'>suku sen</span> <b>dari tahun lepas.</b>"))

# 03 JUMLAH
dots = "".join(f'<circle cx="{150 + (k % 20) * 41}" cy="{860 + (k // 20) * 41}" r="13" fill="{BLUE2 if k < 119 else "#1d2948"}"/>' for k in range(120))
frame("03", "0:08–0:15", "JUMLAH", "“Jumlah dibayar, sebelas perpuluhan tiga bilion ringgit, untuk hampir dua belas juta pemegang unit.”",
      "‘RM11.3 BILION’ mengira dari 0 (tik + ching). Grid 120 titik orang menyala biru satu baris demi satu (1 titik ≈ 100k orang), label ‘11.9 JUTA PEMEGANG UNIT’.",
      blob(BLUE, 540, 700, 500, .6) + top() + kick("JUMLAH AGIHAN") +
      '<div class="c" style="top:450px;font:900 170px Inter;line-height:1;letter-spacing:-6px"><span style="font-size:90px;color:#5b8cff;vertical-align:60px">RM</span>11.3</div>'
      f'<div class="c" style="top:640px">{pill("BILION", "pb", "font-size:40px;padding:22px 48px")}</div>'
      f'<svg style="position:absolute;left:0;top:0" width="1080" height="1920">{dots}</svg>'
      '<div class="c" style="top:1140px;font:900 34px Inter;letter-spacing:5px;line-height:1">11.9 JUTA <span style="color:#8a93ad">PEMEGANG UNIT</span></div>' +
      cap("<b>untuk hampir</b> <span class='k'>dua belas juta</span> <b>pemegang unit.</b>"))

# 04 KIRA
rows = ""
for i, (a, b, note) in enumerate([("RM10,000", "RM600", ""), ("RM50,000", "RM3,000", ""), ("RM300,000", "RM18,000", "HAD MAKSIMUM")]):
    y = 560 + i * 190; hi = i == 2
    rows += (glass(90, y, 900, 160, "border-color:rgba(91,140,255,.7);box-shadow:0 0 60px rgba(47,107,255,.3)" if hi else "") +
             f'<div style="position:absolute;left:140px;top:{y+30}px;font:700 26px Inter;letter-spacing:4px;color:#8a93ad;line-height:1">SIMPAN{" · " + note if note else ""}</div>'
             f'<div style="position:absolute;left:140px;top:{y+72}px;font:900 54px Inter;line-height:1">{a}</div>'
             f'<div style="position:absolute;left:470px;top:{y+76}px;font:900 44px Inter;color:#5b6582;line-height:1">→</div>'
             f'<div style="position:absolute;right:140px;top:{y+64}px;font:900 66px Inter;line-height:1;color:{BLUE2};text-align:right">{b}</div>')
frame("04", "0:15–0:25", "KAU DAPAT BERAPA?", "“Jadi kau dapat berapa? Simpan sepuluh ribu, dapat enam ratus ringgit. Lima puluh ribu, tiga ribu. Penuh tiga ratus ribu, lapan belas ribu ringgit.”",
      "Pill putih ‘KAU DAPAT BERAPA?’. Tiga baris kaca masuk dari kiri ikut sebutan; nilai kanan mengira (tik + ching). Baris RM300k menyala biru, label ‘HAD MAKSIMUM’. Nota kecil: ‘andaian baki penuh setahun’.",
      blob(BLUE, 540, 800, 520, .55) + top() + kick("KIRA DIVIDEN KAU") +
      f'<div class="c" style="top:420px">{pill("KAU DAPAT BERAPA?", "pw", "font-size:36px")}</div>' + rows +
      '<div class="c" style="top:1150px;font:700 28px Inter;color:#5b6582">*andaian baki penuh sepanjang tahun</div>' +
      cap("<b>Penuh tiga ratus ribu,</b> <span class='k'>18 ribu.</span>"))

# 05 WATAK: baki minimum
mon = ["J", "F", "M", "A", "M", "J", "J", "O", "S", "O", "N", "D"]
mb = ""
for i, m in enumerate(mon):
    x = 360 + i * 54; h = 60 if i < 11 else 330; last = i == 11
    mb += (f'<div style="position:absolute;left:{x}px;top:{1150-h}px;width:40px;height:{h}px;border-radius:8px 8px 0 0;background:{BLUE if last else RED};'
           f'{"box-shadow:0 0 40px rgba(47,107,255,.6)" if last else "opacity:.85"}"></div>'
           f'<div style="position:absolute;left:{x-8}px;width:56px;text-align:center;top:1170px;font:900 28px Inter;line-height:1;color:{"#fff" if last else DIM2}">{m}</div>')
frame("05", "0:25–0:32", "WATAK: BAKI MINIMUM", "“Tapi ingat, dia kira ikut purata baki minimum setiap bulan. Duit masuk lewat, tak dapat penuh.”",
      "Karakter 2D (baju biru) di kiri angkat duit, campak ke bulan Disember: bar DIS naik tinggi biru, 11 bulan lain kekal rendah merah. "
      "Pill merah ‘BAKI MINIMUM BULANAN’; muka karakter jadi sedih + ‘?!’ bila pill ‘MASUK LEWAT = TAK PENUH’ keluar. Bunyi duit jatuh, lepas tu drain.",
      blob(BLUE, 300, 800, 420, .5) + blob(RED, 800, 1000, 420, .5) + top() + kick("TAPI INGAT…") +
      f'<div class="c" style="top:420px">{pill("DIKIRA IKUT BAKI MINIMUM BULANAN", "pr", "font-size:30px")}</div>' +
      person(190, 1190, .9, arm_up=True, mood="sad") +
      f'<div style="position:absolute;left:250px;top:640px;padding:16px 26px;border-radius:28px;background:#fff;color:#0a0f1f;font:900 42px Inter;line-height:1">?!</div>'
      f'<div style="position:absolute;left:880px;top:700px;width:110px;height:64px;border-radius:10px;background:#dfe7ff;border:4px solid {BLUE};transform:rotate(-14deg);font:900 28px/56px Inter;color:#0a0f1f;text-align:center">RM</div>'
      + mb +
      f'<div class="c" style="top:1250px">{pill("MASUK LEWAT = TAK DAPAT PENUH", "pw", "font-size:28px")}</div>' +
      cap("<b>Duit masuk lewat,</b> <span class='r'>tak dapat penuh.</span>"))

# 06 BANDING FD
frame("06", "0:32–0:36", "BANDING FD", "“Banding simpanan tetap bank, sekitar dua peratus je.”",
      "Dua bar besar naik serentak: ASB 6.00% biru, FD 12 bulan ±1.95% kelabu. Pill ‘±3X GANDA’ pop.",
      blob(BLUE, 380, 800, 480, .6) + top() + kick("BANDING SIMPANAN TETAP") +
      f'<div style="position:absolute;left:200px;top:560px;width:240px;height:600px;border-radius:24px 24px 0 0;background:{BLUE};box-shadow:0 0 80px rgba(47,107,255,.55)"></div>'
      '<div style="position:absolute;left:180px;width:280px;text-align:center;top:470px;font:900 72px Inter;line-height:1">6.00%</div>'
      '<div style="position:absolute;left:180px;width:280px;text-align:center;top:1185px;font:900 32px Inter;letter-spacing:4px;line-height:1">ASB</div>'
      '<div style="position:absolute;left:640px;top:965px;width:240px;height:195px;border-radius:24px 24px 0 0;background:#2a3352"></div>'
      '<div style="position:absolute;left:620px;width:280px;text-align:center;top:880px;font:900 64px Inter;line-height:1;color:#8a93ad">±1.95%</div>'
      '<div style="position:absolute;left:620px;width:280px;text-align:center;top:1185px;font:900 30px Inter;letter-spacing:3px;line-height:1.2;color:#8a93ad">FD 12 BULAN</div>'
      f'<div style="position:absolute;left:640px;top:620px">{pill("±3X GANDA", "pb", "font-size:38px")}</div>' +
      cap("<b>sekitar</b> <span class='k'>dua peratus</span> <b>je.</b>"))

# 07 BEKU
cells = ""
for d in range(1, 32):
    i = d - 1 + 1   # Dec 2026 starts on Tuesday -> offset 1 (Mon-first)
    col, row = i % 7, i // 7
    x = 120 + col * 122; y = 560 + row * 100; bad = 26 <= d <= 31
    cells += (f'<div style="position:absolute;left:{x}px;top:{y}px;width:108px;height:86px;border-radius:16px;'
              f'background:{"rgba(229,72,77,.85)" if bad else "rgba(14,18,32,.82)"};border:2px solid {"#e5484d" if bad else "rgba(255,255,255,.08)"};'
              f'font:900 34px Inter;line-height:86px;text-align:center;color:{"#fff" if bad else "#8a93ad"};{"box-shadow:0 0 40px rgba(229,72,77,.45)" if bad else ""}">{d}</div>')
frame("07", "0:36–0:44", "TRANSAKSI DIBEKU", "“Satu lagi. Dua puluh enam sampai tiga puluh satu Disember, semua transaksi ASB dibeku. Buka balik satu Januari kat myASNB.”",
      "Kalendar Disember 2026 (Isnin di kiri). Petak 26→31 bertukar merah satu-satu (tik), cop merah ‘TRANSAKSI DIBEKU’. Pill atas kanan bertukar merah ‘● BEKU 26–31 DIS’. "
      "Lepas tu dua pill: biru ‘1 JAN · myASNB’, putih ‘4 JAN · CAWANGAN / EJEN’.",
      blob(RED, 700, 900, 460, .55) + top(red=True) + kick("DISEMBER 2026") +
      "".join(f'<div style="position:absolute;left:{120 + k*122}px;width:108px;text-align:center;top:510px;font:900 26px Inter;color:#5b6582;line-height:1">{n}</div>' for k, n in enumerate("ISRKJSA")) +
      cells +
      f'<div style="position:absolute;left:640px;top:968px;padding:14px 24px;border:8px solid {RED};border-radius:20px;color:{RED};background:rgba(14,18,32,.7);font:900 50px Inter;line-height:1;transform:rotate(-7deg);box-shadow:0 0 50px rgba(229,72,77,.45)">DIBEKU</div>'
      f'<div class="c" style="top:1180px">{pill("1 JAN · myASNB", "pb", "font-size:30px")} &nbsp; {pill("4 JAN · CAWANGAN", "pw", "font-size:30px")}</div>' +
      cap("<b>semua transaksi ASB</b> <span class='r'>dibeku.</span>"))

# 08 SHARE
frame("08", "0:44–0:50", "ENDING: SHARE", "“Ada family yang simpan ASB? Share kat dia.”",
      "Kad chat ‘Group Family’: mesej ditaip ‘Dividen ASB 6 sen tahun ni. Jangan transaksi 26–31 Dis tau’, balasan ‘Ok, terima kasih!’. "
      "Bunyi send. Pill putih ‘SHARE KAT FAMILY ↓’ berdenyut. (Sama macam ending SARA.)",
      blob(BLUE, 540, 800, 520, .6) + top(red=True) + kick("ADA FAMILY SIMPAN ASB?") +
      glass(90, 440, 900, 620) +
      f'<div style="position:absolute;left:130px;top:480px;width:70px;height:70px;border-radius:50%;background:{BLUE};font:900 34px/70px Inter;text-align:center">F</div>'
      '<div style="position:absolute;left:220px;top:487px;font:900 34px Inter;line-height:1">Group Family</div>'
      '<div style="position:absolute;left:220px;top:530px;font:700 24px Inter;color:#8a93ad;line-height:1">Mak, Abah, Along, Angah</div>'
      '<div style="position:absolute;left:130px;top:580px;width:820px;border-top:2px solid rgba(255,255,255,.08)"></div>'
      f'<div style="position:absolute;right:130px;top:630px;max-width:620px;padding:24px 30px;border-radius:28px 28px 6px 28px;background:{BLUE};font:700 36px Inter;line-height:1.3">Dividen ASB 6 sen tahun ni. Jangan transaksi 26–31 Dis tau</div>'
      '<div style="position:absolute;left:130px;top:860px;max-width:520px;padding:24px 30px;border-radius:28px 28px 28px 6px;background:#1d2948;font:700 36px Inter;line-height:1.3"><span style="font:900 24px Inter;color:#5b8cff;letter-spacing:2px">MAK</span><br>Ok, terima kasih!</div>'
      f'<div class="c" style="top:1130px">{pill("SHARE KAT FAMILY ↓", "pw", "font-size:38px;padding:24px 50px")}</div>' +
      cap("<b>Ada family yang simpan ASB?</b>"))

cells = "".join(
    f'<div class="cell"><div class="wrap"><div class="f">{b}</div></div><div class="no">{no} · {t} · {ti}</div>'
    f'<div class="vo">{vo}</div><div class="fx">{fx}</div></div>' for no, t, ti, vo, fx, b in F)
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}.grid{{grid-template-columns:repeat(4,405px)}}body{{width:1840px}}</style></head><body>
<h1>STORYBOARD v1: "ASB 6 Sen" · style MERAH BIRU</h1>
<div class="sub">Rupa sama macam video SARA / ECRL: latar hitam cahaya biru, grid halus, <b>biru, merah, hitam, putih sahaja</b>, kad kaca, pill, satu nombor besar setiap babak, kapsyen satu baris. 1080×1920 · ±50 s (ikut VO).<br>
<span style="color:#5b8cff">biru = duit masuk / ASB</span>, <span style="color:#e5484d">merah = benda kena hati-hati (baki minimum, transaksi dibeku)</span> · karakter 2D di babak 5 · pill atas kanan ‘● 6.00 SEN’ bertukar merah ‘● BEKU 26–31 DIS’ di babak 7 · ending: share kat family.</div>
<div class="grid">{cells}</div></body></html>"""
open(f"{ROOT}/boards/storyboard.html", "w").write(html)
print("ok", len(F), "frames")
