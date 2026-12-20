"""Storyboard for "Adab Pun Biar Setaraf" (10 adab dalam tren) in the MERAH BIRU look.
Frames are authored at 1080x1920 and shown at 0.375.
python3 tools/storyboard.py  -> boards/storyboard.html
node boards/shot.cjs boards/storyboard.html boards/storyboard.png 1.6"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLUE, BLUE2, RED, WHITE, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"
SKIN = "#e6cdb6"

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
.h{position:absolute;left:60px;right:60px;text-align:center;font:900 76px Inter;line-height:1.02;letter-spacing:-2px}
"""

# ---- icons (viewBox 0 0 100 100, white line art) -------------------------------------------------
S = 'fill="none" stroke="#fff" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"'
SEAT = '<path d="M30 18h24a6 6 0 0 1 6 6v30H30a6 6 0 0 1-6-6V24a6 6 0 0 1 6-6z"/><path d="M24 56h40a5 5 0 0 1 5 5v4H24z"/>'
ICON = {
    1: f'<g {S}>{SEAT}<path d="M46 66v14M34 84h24"/><path d="M12 42a38 30 0 0 0 10 26M88 42a38 30 0 0 1-10 26"/><path d="M8 62l14 6 2-14M92 62l-14 6-2-14"/></g>',
    2: f'<g {S}><path d="M14 24h26v36H14zM58 24h26v36H58z"/><path d="M10 60h34v8H10zM54 60h34v8H54z"/><path d="M18 68v14M36 68v14M62 68v14M80 68v14"/></g>',
    3: f'<g {S}><path d="M22 52h28a5 5 0 0 1 5 5v24H22z"/><path d="M22 52V30"/><path d="M40 84v8"/><circle cx="58" cy="12" r="7"/><path d="M58 20l-4 18M54 38l-10 10M54 38l10 6M57 26l-12-4M57 26l14 6"/><path d="M76 46l8-4M78 54l9 0"/></g>',
    4: f'<g {S}><path d="M16 30l34-14 14 34-30 12z"/><path d="M64 50c6 4 8 10 6 16"/><path d="M48 78c10-4 30-4 40 2-10 6-30 6-40-2z"/><path d="M70 66v4"/></g>',
    5: f'<g {S}><path d="M18 22h28a6 6 0 0 1 6 6v44H18z"/><path d="M18 72h48v10H18z"/><path d="M56 44l20-14 14 18-20 14z"/><path d="M40 50c4 4 8 0 12 4"/></g>',
    6: f'<g {S}><path d="M58 84V68c8-2 12-6 12-12l6-4-6-6c0-18-12-30-30-30S12 28 12 46c0 12 6 20 14 24v14"/><path d="M80 36l10-6M82 48h12M80 60l10 6"/></g>',
    7: f'<g {S}><path d="M8 48h16v18H8zM76 48h16v18H76z"/><path d="M12 66v14M88 66v14"/><circle cx="52" cy="12" r="7"/><path d="M50 22l-6 26 10 12-4 22M46 40l-12 8M50 26l14 14M44 48l-10 30"/><path d="M26 88c14 6 34 6 48 0" stroke-dasharray="4 8"/></g>',
    8: f'<g {S}><path d="M10 60c0-14 10-22 24-22s24 8 24 22z"/><path d="M8 66h52M10 74h48v6H10z"/><path d="M66 32h22l-4 52H70z"/><path d="M78 32l6-18 8-2"/><circle cx="64" cy="82" r="8"/></g>',
    9: f'<g {S}><rect x="8" y="24" width="64" height="48" rx="8"/><path d="M34 38l16 10-16 10z" fill="#fff"/><path d="M80 38c4 6 4 14 0 20M88 32c7 10 7 22 0 32"/></g>',
    10: f'<g {S}><path d="M14 22h20a6 6 0 0 1 6 6v34H14z"/><path d="M14 62h60v12H14z"/><path d="M40 56l28-16c6-4 12-2 14 4l6 10c2 4-2 8-6 8H44"/><path d="M62 44l4 8M70 40l4 8"/></g>',
}
TITLE = {1: "Pusing kerusi sesuka hati", 2: "Duduk tempat orang lain", 3: "Anak lompat atas kerusi",
         4: "Tumpah air, tak bersihkan", 5: "Lap tangan / hidung pada kerusi", 6: "Berbual terlalu kuat",
         7: "Berlegar halang laluan", 8: "Tinggal sisa makanan", 9: "Video tanpa fon telinga",
         10: "Letak kaki atas kerusi"}
PUNCH = {1: "BUKAN KERUSI PEJABAT", 2: "IKUT NOMBOR TIKET", 3: "BUKAN TAMAN PERMAINAN", 4: "LAP. SIAP.",
         5: "TISU DAH LAMA DICIPTA", 6: "BUKAN SIARAN LANGSUNG", 7: "BUKAN MELAWAT WAD", 8: "BUKAN LEPAS KENDURI",
         9: "PAKAI FON TELINGA", 10: "ORANG NAK DUDUK SITU"}


def icon(n, x, y, size, col="#fff"):
    return (f'<svg style="position:absolute;left:{x}px;top:{y}px" width="{size}" height="{size}" viewBox="0 0 100 100">'
            + ICON[n].replace("#fff", col) + '</svg>')

def xbadge(x, y, d=110):
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{d}px;height:{d}px;border-radius:50%;background:{RED};'
            f'box-shadow:0 0 0 6px #fff,0 0 40px {RED};font:900 {int(d*.55)}px/{d}px Inter;text-align:center;color:#fff">✕</div>')

def tick(x, y, d=110):
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{d}px;height:{d}px;border-radius:50%;background:{BLUE};'
            f'box-shadow:0 0 0 6px #fff,0 0 40px {BLUE};font:900 {int(d*.55)}px/{d}px Inter;text-align:center;color:#fff">✓</div>')

def top(label, red=True):
    st = ("background:rgba(229,72,77,.18);border:2px solid rgba(229,72,77,.7)" if red else
          "background:rgba(47,107,255,.16);border:2px solid rgba(91,140,255,.6)")
    return f'<div class="top"><i></i>ECRL · ADAB TREN</div><div class="clock" style="{st}">● {label}</div>'

def blob(col, x, y, r, a=.55):
    return f'<div class="blob" style="left:{x-r}px;top:{y-r}px;width:{2*r}px;height:{2*r}px;background:radial-gradient(circle,{col} 0,transparent 68%);opacity:{a}"></div>'

def kick(t, y=318): return f'<div class="kick" style="top:{y}px">{t}</div>'
def cap(h): return f'<div class="cap">{h}</div>'
def pill(t, cls="pw", extra=""): return f'<span class="pill {cls}" style="{extra}">{t}</span>'

def progress(n, y=1300):
    """10 dots, done ones red, current one big red, rest dim."""
    out = ""
    for i in range(1, 11):
        x = 540 - 9 * 38 + (i - 1) * 76
        if i < n: st = f"width:22px;height:22px;background:{RED};opacity:.7"
        elif i == n: st = f"width:34px;height:34px;background:{RED};box-shadow:0 0 0 5px #fff,0 0 24px {RED}"
        else: st = "width:22px;height:22px;background:rgba(255,255,255,.14)"
        d = 34 if i == n else 22
        out += f'<div style="position:absolute;left:{x-d/2:.0f}px;top:{y-d/2:.0f}px;border-radius:50%;{st}"></div>'
    return out

def item(n, extra=""):
    """Template for one of the 10 'jangan' beats."""
    return (blob(BLUE, 540, 640, 460, .45) + blob(RED, 540, 1050, 380, .35) + top(f"{n}/10") + kick(f"JANGAN · #{n:02d}") +
            '<div class="glass" style="left:190px;top:400px;width:700px;height:560px"></div>' +
            icon(n, 330, 450, 420) + xbadge(780, 370) +
            f'<div class="h" style="top:1000px">{TITLE[n]}</div>' +
            f'<div class="c" style="top:1170px">{pill(PUNCH[n], "pb")}</div>' + extra)

# ---- 2D train interior (scene 02) ---------------------------------------------------------------------
def seat(x, y, s=1.0, col=BLUE):
    w, h = 170 * s, 250 * s
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h*.72}px;border-radius:{26*s}px {26*s}px 10px 10px;background:{col};'
            f'box-shadow:inset 0 -10px 0 rgba(0,0,0,.2)"><div style="position:absolute;left:18%;right:18%;top:8%;height:22%;border-radius:8px;background:rgba(255,255,255,.75)"></div></div>'
            f'<div style="position:absolute;left:{x-10*s}px;top:{y+h*.66}px;width:{w+20*s}px;height:{h*.2}px;border-radius:12px;background:#1f4fd6"></div>')

def kid(x, y):
    return (f'<svg style="position:absolute;left:{x}px;top:{y}px" width="220" height="300" viewBox="0 0 220 300">'
            f'<circle cx="110" cy="52" r="36" fill="{SKIN}"/><path d="M78 40c4-22 56-26 64 2-14-8-46-8-64-2z" fill="#20263a"/>'
            '<circle cx="98" cy="54" r="4" fill="#15171c"/><circle cx="122" cy="54" r="4" fill="#15171c"/><path d="M98 70q12 12 24 0" stroke="#15171c" stroke-width="5" fill="none" stroke-linecap="round"/>'
            '<path d="M80 96h60l6 84H74z" fill="#fff"/><path d="M80 104L40 60M140 104l40-44" stroke="' + SKIN + '" stroke-width="16" stroke-linecap="round"/>'
            '<path d="M92 178l-22 70M128 178l22 70" stroke="#20263a" stroke-width="20" stroke-linecap="round"/>'
            f'<path d="M52 246h34v18H46zM134 246h34l6 18h-40z" fill="{RED}"/>'
            '<path d="M30 270c10 4 20 4 30 0M150 270c10 4 20 4 30 0" stroke="rgba(255,255,255,.5)" stroke-width="5" fill="none" stroke-linecap="round"/></svg>'
            '<svg style="position:absolute;left:' + str(x - 40) + 'px;top:' + str(y + 30) + 'px" width="300" height="120" viewBox="0 0 300 120">'
            '<path d="M10 20l20 10M10 60h24M270 20l-20 10M270 60h-24" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".7"/></svg>')

def passenger(x, y, s=1.0):
    return (f'<svg style="position:absolute;left:{x}px;top:{y}px" width="{150*s}" height="{220*s}" viewBox="0 0 150 220">'
            f'<circle cx="75" cy="50" r="34" fill="{SKIN}"/><path d="M42 44c2-30 62-34 68 0-18-10-50-10-68 0z" fill="#3a3f52"/>'
            '<path d="M58 52h14M80 52h14" stroke="#15171c" stroke-width="5" stroke-linecap="round"/><path d="M62 72h26" stroke="#15171c" stroke-width="5" stroke-linecap="round"/>'
            '<path d="M30 220c0-60 20-120 45-120s45 60 45 120z" fill="#8a93ad"/></svg>')

F = []
def frame(no, t, title, vo, fx, body):
    F.append((no, t, title, vo, fx, body))

# 01 HOOK
frame("01", "0:00–0:05", "HOOK", "“Kereta api bertaraf dunia. Tapi adab kita… setaraf ke?”",
      "Frame 0 = thumbnail. ‘BERTARAF DUNIA’ besar putih, garis biru bergerak (tren laju) di belakang. Pada ‘adab kita’ "
      "perkataan ‘ADAB?’ merah hentak masuk (bunyi hit), pill ‘SETARAF KE?’. Blob merah naik dari bawah.",
      blob(BLUE, 540, 560, 500) + blob(RED, 540, 1150, 420, .5) + top("10 ADAB TREN") + kick("ECRL · ERA BAHARU") +
      '<svg style="position:absolute;left:0;top:430px" width="1080" height="300" viewBox="0 0 1080 300">'
      + "".join(f'<path d="M{-100+i*170} {40+i*37%220} h{260+i*13%120}" stroke="{BLUE2}" stroke-width="{4+i%3*3}" stroke-linecap="round" opacity="{.25+i%4*.12}"/>' for i in range(9)) + '</svg>'
      '<div class="h" style="top:470px;font-size:98px">KERETA API<br>BERTARAF DUNIA</div>'
      f'<div class="c big" style="top:780px;color:{RED};font-size:230px;text-shadow:0 0 90px rgba(229,72,77,.55)">ADAB?</div>'
      f'<div class="c" style="top:1040px">{pill("SETARAF KE?", "pr")}</div>' +
      cap("<b>Tapi</b> <span class='r'>adab kita…</span> <b>setaraf ke?</b>"))

# 02 ANAK MELOMPAT
frame("02", "0:05–0:13", "VIDEO TULAR", "“Ada ibu bapa kongsi video anak melompat-lompat atas kerusi ECRL. Bagi keluarga, comel. Bagi satu gerabak? Tahan sabar.”",
      "Lakaran 2D dalam gerabak: kerusi biru (macam poster), budak berkasut merah melompat (bob naik turun, tapak kasut tinggal kesan). "
      "Pill biru ‘KELUARGA: COMEL’ pop kiri; pada ‘satu gerabak’ kepala penumpang lain muncul, pill merah ‘SATU GERABAK: SABAR…’.",
      blob(BLUE, 540, 700, 500) + top("10 ADAB TREN") + kick("DIKONGSI DI MEDIA SOSIAL") +
      '<div class="glass" style="left:60px;top:400px;width:960px;height:720px;overflow:hidden"></div>'
      '<div style="position:absolute;left:60px;top:400px;width:960px;height:200px;border-radius:32px 32px 0 0;background:linear-gradient(180deg,rgba(91,140,255,.15),transparent)"></div>'
      + "".join(f'<div style="position:absolute;left:{110+i*230}px;top:430px;width:190px;height:120px;border-radius:18px;border:3px solid rgba(255,255,255,.12);background:rgba(91,140,255,.08)"></div>' for i in range(4))
      + seat(140, 640) + seat(800, 640) + seat(380, 700, .9) + kid(400, 480) + passenger(820, 560, .9) +
      f'<div style="position:absolute;left:90px;top:1000px">{pill("KELUARGA: COMEL", "pb", "font-size:26px;padding:16px 26px")}</div>'
      f'<div style="position:absolute;right:90px;top:1000px">{pill("SATU GERABAK: SABAR…", "pr", "font-size:26px;padding:16px 26px")}</div>'
      + f'<div style="position:absolute;left:250px;top:1180px;font:700 24px Inter;color:{DIM2};letter-spacing:2px">*ilustrasi, bukan rakaman sebenar</div>' +
      cap("<b>Bagi satu gerabak?</b> <span class='r'>Tahan sabar.</span>"))

# 03 10 PERKARA
tiles = ""
for i in range(10):
    cx, cy = 115 + (i % 5) * 178, 560 + (i // 5) * 210
    tiles += (f'<div class="glass" style="left:{cx}px;top:{cy}px;width:160px;height:180px;border-radius:24px"></div>'
              + icon(i + 1, cx + 25, cy + 18, 110, "rgba(255,255,255,.55)")
              + f'<div style="position:absolute;left:{cx}px;top:{cy+136}px;width:160px;text-align:center;font:900 26px Inter;color:{DIM}">#{i+1:02d}</div>')
frame("03", "0:13–0:16", "10 PERKARA", "“Jadi, ni sepuluh benda jangan buat dalam tren.”",
      "‘10’ besar mengira 0 → 10 (tik setiap nombor), 10 jubin ikon pop satu-satu macam papan.",
      blob(BLUE, 540, 640, 480) + top("10 ADAB TREN") + kick("JANGAN BUAT DALAM TREN") +
      f'<div class="c big" style="top:380px;font-size:170px">10</div>' + tiles +
      f'<div class="c" style="top:1030px">{pill("SENARAI · PUBLIC HEALTH MALAYSIA", "pw", "font-size:26px")}</div>' +
      cap("<b>sepuluh benda</b> <span class='r'>jangan buat</span> <b>dalam tren.</b>"))

# 04–08 item beats (template shown on five of the ten)
frame("04", "0:16–0:20", "#01 PUSING KERUSI", "“Satu, pusing kerusi sesuka hati. Ni bukan kerusi pejabat.”",
      "TEMPLAT setiap item (±3.5 s): kad kaca, ikon garis putih melukis diri, ikon kerusi berpusing 360° sekali, ✕ merah hentak (bunyi hit). "
      "Tajuk putih, pill biru = punchline. Titik kemajuan 10 di bawah. Pill atas kanan kira ‘1/10’ → ‘10/10’.",
      item(1, progress(1)) + cap("<b>Ni bukan</b> <span class='k'>kerusi pejabat.</span>"))
frame("05", "0:23–0:27", "#03 ANAK LOMPAT", "“Tiga, biar anak pijak kerusi dengan kasut. Ni bukan taman permainan.”",
      "Ikon budak melompat (bob), tapak kasut kotor muncul atas kerusi satu-satu. Panggil balik babak 02.",
      item(3, progress(3)) + cap("<b>Ni bukan</b> <span class='k'>taman permainan.</span>"))
frame("06", "0:33–0:37", "#06 SUARA KUAT", "“Enam, berbual kuat. Satu gerabak tak perlu tahu kisah rumah tangga kau.”",
      "Gelombang bunyi keluar dari mulut ikon, meter desibel merah naik penuh; gelembung chat kecil ‘…kisah rumah tangga’ terbang ke 6 kepala penumpang.",
      item(6, progress(6) + "".join(f'<div style="position:absolute;left:{250+i*110}px;top:1340px;width:44px;height:44px;border-radius:50%;background:{DIM2}"></div>' for i in range(6)))
      + cap("<b>tak perlu tahu kisah</b> <span class='r'>rumah tangga kau.</span>"))
frame("07", "0:41–0:45", "#08 SAMPAH", "“Lapan, tinggal sampah. Ni bukan lepas kenduri.”",
      "Burger dan cawan jatuh, cebisan sampah bertabur di bawah kad (bunyi plastik). ✕ hentak.",
      item(8, progress(8)) + cap("<b>Ni bukan</b> <span class='r'>lepas kenduri.</span>"))
frame("08", "0:48–0:52", "#10 KAKI ATAS KERUSI", "“Sepuluh, letak kaki atas kerusi. Orang lain nak duduk situ.”",
      "Kaki berkasut naik atas kerusi depan. Titik kemajuan terakhir jadi merah, pill atas ‘10/10’ berdenyut.",
      item(10, progress(10)) + cap("<b>Orang lain</b> <span class='k'>nak duduk situ.</span>"))

# 09 RECAP: ✕ -> ✓
tiles2 = ""
for i in range(10):
    cx, cy = 115 + (i % 5) * 178, 450 + (i // 5) * 210
    tiles2 += (f'<div class="glass" style="left:{cx}px;top:{cy}px;width:160px;height:180px;border-radius:24px;border-color:rgba(91,140,255,.55)"></div>'
               + icon(i + 1, cx + 25, cy + 18, 110) + tick(cx + 112, cy - 18, 60))
frame("09", "0:52–0:57", "KITA YANG AJAR", "“Anak memang teruja, tapi orang dewasa yang kena ajar.”",
      "Semua 10 jubin muncul semula dengan ✕ merah, kemudian satu-satu bertukar jadi ✓ biru (ding menaik). Blob merah pudar, biru ambil alih.",
      blob(BLUE, 540, 700, 540) + top("10/10", red=False) + kick("ANAK TERUJA, ITU BIASA") + tiles2 +
      '<div class="h" style="top:930px">Orang dewasa<br><span style="color:#5b8cff">yang kena ajar.</span></div>' +
      cap("<b>tapi orang dewasa</b> <span class='k'>yang kena ajar.</span>"))

# 10 ENDING share
frame("10", "0:57–1:03", "ENDING: SHARE", "“Kereta api dah canggih. Adab pun, biar setaraf. Share kat family yang nak naik ECRL.”",
      "‘ADAB PUN BIAR SETARAF’ (SETARAF biru, disapu). Kad chat ‘Group Family’: mesej ditaip (bunyi taip), "
      "balasan biru masuk (bunyi send). Pill ‘SHARE KAT FAMILY ↓’. Akhir sama dengan frame 0 untuk loop.",
      blob(BLUE, 540, 640, 520) + top("10/10", red=False) + kick("KERETA API DAH CANGGIH") +
      '<div class="h" style="top:400px;font-size:96px">ADAB PUN<br>BIAR <span style="color:#5b8cff">SETARAF</span></div>'
      '<div class="glass" style="left:110px;top:680px;width:860px;height:440px"></div>'
      f'<div style="position:absolute;left:150px;top:715px;font:900 30px Inter;letter-spacing:4px;color:{DIM}">GROUP FAMILY · 8 AHLI</div>'
      '<div style="position:absolute;left:150px;top:780px;max-width:560px;padding:22px 30px;border-radius:28px 28px 28px 8px;background:rgba(255,255,255,.1);font:700 34px/1.25 Inter">Weekend ni jom bawa budak2 naik ECRL!</div>'
      f'<div style="position:absolute;right:150px;top:920px;max-width:560px;padding:22px 30px;border-radius:28px 28px 8px 28px;background:{BLUE};font:700 34px/1.25 Inter">Boleh. Tapi baca 10 adab ni dulu ↓</div>'
      f'<div style="position:absolute;right:150px;top:1050px;font:700 24px Inter;color:{DIM}">✓✓ dibaca</div>'
      f'<div class="c" style="top:1200px">{pill("SHARE KAT FAMILY ↓", "pw")}</div>' +
      cap("<b>Adab pun,</b> <span class='k'>biar setaraf.</span>"))

cells = "".join(
    f'<div class="cell"><div class="wrap"><div class="f">{b}</div></div><div class="no">{no} · {t} · {ti}</div>'
    f'<div class="vo">{vo}</div><div class="fx">{fx}</div></div>' for no, t, ti, vo, fx, b in F)
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<h1>STORYBOARD v1: "Adab Pun Biar Setaraf" · style MERAH BIRU</h1>
<div class="sub">Sambungan video ECRL, rupa sama (merah biru explainer): latar hitam cahaya biru, grid halus, <b>biru, merah, hitam, putih sahaja</b>, kad kaca, pill, kapsyen satu baris. 1080×1920 · ±60 s (masa sebenar ikut VO).<br>
<b>Untuk topik ni:</b> <span style="color:#e5484d">merah = ✕ jangan buat</span>, <span style="color:#5b8cff">biru = punchline / adab betul</span> · 10 item guna <b>satu templat</b> (ikon garis putih + ✕ merah + tajuk + pill punchline + 10 titik kemajuan), 5 ditunjuk di sini · pill atas kanan kira ‘1/10’ → ‘10/10’ · babak 02 ilustrasi 2D (budak kasut merah atas kerusi biru), bukan rakaman · ending: ✕ jadi ✓, kad Group Family, SHARE KAT FAMILY.</div>
<div class="grid">{cells}</div></body></html>"""
open(f"{ROOT}/boards/storyboard.html", "w").write(html)
print("ok", len(F), "frames")
