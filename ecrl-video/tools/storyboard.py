"""Storyboard for "Pintu Tak Buka" in the MERAH BIRU look. Frames are authored at 1080x1920 and shown at 0.375.
python3 tools/storyboard.py  -> boards/storyboard.html (render: node boards/shot.cjs boards/storyboard.html boards/storyboard.png 1.6)"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLUE, BLUE2, RED, WHITE, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"
PHOTOS = set()
import json
MAP = json.load(open(f"{ROOT}/assets/geo/map.json"))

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
    txt = "● 15 TERLEPAS" if red else "● ME32 · 9.54 PG"
    return f'<div class="top"><i></i>ECRL 2026 · ISU SEMASA</div><div class="clock" style="{st}">{txt}</div>'

def blob(col, x, y, r, a=.55):
    return f'<div class="blob" style="left:{x-r}px;top:{y-r}px;width:{2*r}px;height:{2*r}px;background:radial-gradient(circle,{col} 0,transparent 68%);opacity:{a}"></div>'

def kick(t, y=318): return f'<div class="kick" style="top:{y}px">{t}</div>'
def cap(h): return f'<div class="cap">{h}</div>'
def pill(t, cls="pw", extra=""): return f'<span class="pill {cls}" style="{extra}">{t}</span>'

F = []
def frame(no, t, title, vo, fx, body):
    F.append((no, t, title, vo, fx, body))

ST = {s["id"]: s for s in MAP["stations"]}
def peta(x, y, w, view=None, route=1.0, upto=None, train=None, dim_after=None, pins=(), labels=True):
    vb = view or (0, 0, MAP["w"], MAP["h"]); h = w * vb[3] / vb[2]; sc = vb[2] / w
    st = "".join(f'<path d="{s["d"]}" fill="#141c33" stroke="rgba(255,255,255,.14)" stroke-width="{2*sc:.2f}"/>' for s in MAP["states"].values())
    L = MAP["route_len"]; done = L * route
    r = (f'<path d="{MAP["route"]}" fill="none" stroke="rgba(91,140,255,.25)" stroke-width="{6*sc:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
         f'<path d="{MAP["route"]}" fill="none" stroke="{BLUE}" stroke-width="{7*sc:.2f}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{done:.1f} {L:.1f}" style="filter:drop-shadow(0 0 {10*sc:.1f}px {BLUE})"/>')
    dots = ""
    for i, s in enumerate(MAP["stations"]):
        if MAP["route_at"][i] > done + 1: continue
        big = s["id"] in ("gombak", "kotasas", "kt", "kb")
        col = RED if s["id"] in pins else "#fff"
        dots += f'<circle cx="{s["x"]}" cy="{s["y"]}" r="{(11 if big else 7)*sc:.1f}" fill="{col}" stroke="{BLUE}" stroke-width="{3*sc:.1f}"/>'
    if train:
        tx, ty = train
        dots += f'<circle cx="{tx}" cy="{ty}" r="{18*sc:.1f}" fill="{RED}" style="filter:drop-shadow(0 0 {14*sc:.1f}px {RED})"/><circle cx="{tx}" cy="{ty}" r="{8*sc:.1f}" fill="#fff"/>'
    out = f'<svg style="position:absolute;left:{x}px;top:{y}px;overflow:hidden" width="{w}" height="{h:.0f}" viewBox="{" ".join(map(str, vb))}">{st}{r}{dots}</svg>'
    if labels:
        for i, s in enumerate(MAP["stations"]):
            if MAP["route_at"][i] > done + 1 or s["id"] not in ("gombak", "kotasas", "kt", "kb"): continue
            px = x + (s["x"] - vb[0]) / sc; py = y + (s["y"] - vb[1]) / sc
            if not (x < px < x + w and y < py < y + h): continue
            right = s["id"] in ("kt", "kotasas") and px + 26 + len(s["name"]) * 24 < 1040
            col = RED if s["id"] in pins else WHITE
            out += (f'<div style="position:absolute;{"left" if right else "right"}:{(px + 26) if right else (1080 - px + 26):.0f}px;top:{py-15:.0f}px;'
                    f'font:900 30px Inter;line-height:1;letter-spacing:4px;color:{col};white-space:nowrap">{s["name"]}</div>')
    return out

def door(x, y, w, h, bad=False, n=""):
    col = RED if bad else BLUE
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:12px;border:4px solid {col};background:rgba(14,18,32,.9);box-shadow:0 0 30px {col}55">'
            f'<div style="position:absolute;left:50%;top:10px;bottom:10px;width:3px;background:{col};opacity:.7"></div>'
            f'<div style="position:absolute;left:12px;top:22px;width:calc(50% - 22px);height:42%;border-radius:6px;background:rgba(91,140,255,.12)"></div>'
            f'<div style="position:absolute;right:12px;top:22px;width:calc(50% - 22px);height:42%;border-radius:6px;background:rgba(91,140,255,.12)"></div></div>'
            + (f'<div style="position:absolute;left:{x}px;top:{y+h+18}px;width:{w}px;text-align:center;font:900 30px Inter;line-height:1;color:{col}">{n}</div>' if n else ""))

# 01 HOOK
frame("01", "0:00–0:06", "HOOK", "“Beli tiket ke Kuala Terengganu… tapi pintu tren tak buka. Lima belas penumpang terpaksa ikut sampai Kota Bharu.”",
      "Frame 0 = thumbnail. Pintu tren besar (dua panel kaca) tertutup, palang merah ✕ dilukis pada ‘tak buka’ (bunyi buzzer pendek). "
      "‘15’ merah gergasi pop pada ‘lima belas’, pill ‘TERLEPAS STESEN’. Blob merah dari bawah.",
      blob(BLUE, 540, 600, 480) + blob(RED, 540, 1200, 420, .45) + top() + kick("ECRL · STESEN KUALA TERENGGANU") +
      door(300, 420, 480, 520, bad=True) +
      f'<svg style="position:absolute;left:390px;top:530px" width="300" height="300" viewBox="0 0 100 100"><path d="M18 18L82 82M82 18L18 82" stroke="{RED}" stroke-width="10" stroke-linecap="round" style="filter:drop-shadow(0 0 10px {RED})"/></svg>'
      f'<div class="c big" style="top:1000px;color:{RED};font-size:170px;text-shadow:0 0 80px rgba(229,72,77,.5)">15</div>'
      f'<div class="c" style="top:1170px">{pill("PENUMPANG TERLEPAS STESEN", "pr")}</div>' +
      cap("<b>tapi pintu tren</b> <span class='r'>tak buka.</span>"))

# 02 PETA laluan
frame("02", "0:06–0:11", "PETA: LALUAN ECRL", "“ECRL baru dua hari beroperasi. Laluan Gombak ke Kota Bharu, empat jam.”",
      "Peta Semenanjung naik. Garis biru dilukis dari Gombak ikut pantai timur ke Kota Bharu (stroke draw 1.6 s), stesen pop satu-satu (tik). "
      "Pill putih ‘MULA 12 DIS 2026’ dan nombor ‘4 JAM’ mengira pada ‘empat jam’.",
      blob(BLUE, 600, 800, 520) + top() + kick("LALUAN ECRL · FASA 1") +
      peta(90, 400, 900, route=1.0) +
      f'<div style="position:absolute;left:90px;top:1040px">{pill("MULA 12 DIS 2026", "pw")}</div>'
      f'<div style="position:absolute;left:96px;top:880px;font:900 120px Inter;line-height:1;letter-spacing:-4px">4 <span style="font-size:56px;letter-spacing:0">JAM</span></div>' +
      cap("<b>Laluan Gombak ke</b> <span class='k'>Kota Bharu,</span> <b>empat jam.</b>"))

# 03 9:54
kt = ST["kt"]
frame("03", "0:11–0:17", "9:54 PAGI · ME32", "“Isnin, pukul sembilan lima puluh empat pagi, tren ME32 berhenti di Stesen Kuala Terengganu.”",
      "Jam digital besar ‘9:54’ mengira dari 9:00. Label Dymo ‘TREN ME32’. Peta kecil di bawah zoom ke KT, pin putih berdenyut (bunyi ding stesen).",
      blob(BLUE, 540, 640, 480) + top() + kick("ISNIN · 14 DIS 2026") +
      '<div class="c big" style="top:420px;font-size:240px">9:54</div>'
      f'<div class="c" style="top:660px;font:900 40px Inter;letter-spacing:8px;color:{DIM}">PAGI</div>'
      f'<div class="c" style="top:740px">{pill("TREN ME32", "pb")}</div>' +
      peta(240, 840, 600, view=(560, 230, 300, 230), route=1.0) +
      f'<div style="position:absolute;left:{240+(kt["x"]-560)*2-40:.0f}px;top:{840+(kt["y"]-230)*2-40:.0f}px;width:80px;height:80px;border-radius:50%;border:5px solid #fff;opacity:.7"></div>' +
      cap("<b>berhenti di Stesen</b> <span class='k'>Kuala Terengganu.</span>"))

# 04 PINTU 2
frame("04", "0:17–0:24", "PINTU NO. 2", "“Tapi satu pintu, pintu nombor dua di koc pertama, tak terbuka. Pintu lain berfungsi biasa.”",
      "Lakaran koc 1 (kotak kaca panjang) dengan 4 pintu. Kamera ‘scan’ dari kiri; pintu 2 bertukar merah dengan ✕ hentak. "
      "Pada ‘pintu lain berfungsi biasa’, ✓ biru pop atas pintu 1, 3, 4.",
      blob(RED, 360, 760, 420, .45) + top(red=True) + kick("KOC 1") +
      '<div class="glass" style="left:50px;top:440px;width:980px;height:520px"></div>' +
      "".join(door(90 + i * 232, 520, 200, 330, bad=(i == 1), n=f"PINTU {i+1}") for i in range(4)) +
      "".join(f'<div style="position:absolute;left:{90+i*232+70}px;top:440px;width:60px;height:60px;border-radius:50%;background:{BLUE};box-shadow:0 0 0 4px #fff;font:900 34px/60px Inter;text-align:center">✓</div>' for i in (0, 2, 3)) +
      f'<div style="position:absolute;left:{90+232+60}px;top:430px;width:80px;height:80px;border-radius:50%;background:{RED};box-shadow:0 0 0 4px #fff,0 0 30px {RED};font:900 44px/80px Inter;text-align:center">✕</div>'
      f'<div class="c" style="top:1080px">{pill("1 PINTU GAGAL · LAIN OK", "pw")}</div>' +
      cap("<b>pintu nombor dua di</b> <span class='r'>koc pertama,</span>"))

# 05 PETA zoom KT -> KB
kb = ST["kb"]; VB = (380, 90, 460, 400)
frame("05", "0:24–0:31", "PETA: TERBAWA KE KB", "“Tren terus bergerak. Lima belas penumpang terbawa lebih sejam lagi, sampai Kota Bharu.”",
      "Peta zoom ke Terengganu–Kelantan. Titik tren merah bergerak dari KT ke KB ikut garis (2.5 s). KT jadi pin merah ‘TERLEPAS’. "
      "Jam kecil ‘+1 JAM’ mengira semasa tren bergerak. ‘15’ pop pada ‘lima belas’.",
      blob(RED, 540, 900, 460, .5) + top(red=True) + kick("KUALA TERENGGANU → KOTA BHARU") +
      peta(60, 400, 960, view=VB, route=1.0, train=(kb["x"] + 20, kb["y"] + 22), pins=("kt",)) +
      f'<div style="position:absolute;left:{60+(kt["x"]-VB[0])*960/460+30:.0f}px;top:{400+(kt["y"]-VB[1])*960/460+30:.0f}px">{pill("TERLEPAS", "pr")}</div>'
      f'<div style="position:absolute;left:640px;top:440px;text-align:center"><div class="big" style="font-size:150px;color:{RED}">15</div><div style="font:900 28px Inter;letter-spacing:5px;color:{DIM};margin-top:8px">PENUMPANG</div></div>'
      f'<div style="position:absolute;left:90px;top:1130px">{pill("+1 JAM LEBIH", "pw")}</div>' +
      cap("<b>terbawa lebih sejam lagi,</b> <span class='r'>sampai Kota Bharu.</span>"))

# 06 MRL MOHON MAAF
frame("06", "0:31–0:39", "MRL MOHON MAAF", "“MRL sahkan kejadian ni dan mohon maaf. Penumpang diberi makan tengah hari percuma dan ruang menunggu VIP.”",
      "Kad petikan kaca masuk, “ biru, ‘mohon maaf’ disapu biru. Dua jubin kaca dengan ✓ biru pop ikut sebutan: MAKAN TENGAH HARI PERCUMA · RUANG MENUNGGU VIP.",
      blob(BLUE, 540, 760, 500) + top(red=True) + kick("MALAYSIA RAIL LINK (MRL)") +
      '<div class="glass" style="left:80px;top:420px;width:920px;height:300px"></div>'
      f'<div style="position:absolute;left:130px;top:440px;font:900 150px Inter;color:{BLUE};line-height:1">“</div>'
      f'<div class="c" style="top:520px;font:900 80px Inter;letter-spacing:-2px;line-height:1.05">kami <span style="color:{BLUE2}">mohon<br>maaf</span></div>'
      f'<div class="c" style="top:750px;font:900 28px Inter;letter-spacing:6px;color:{DIM}">MRL SAHKAN KEJADIAN</div>' +
      "".join(f'<div class="glass" style="left:{80+i*470}px;top:840px;width:450px;height:260px"></div>'
              f'<div style="position:absolute;left:{80+i*470+175}px;top:870px;width:100px;height:100px;border-radius:50%;background:{BLUE};box-shadow:0 0 0 5px #fff;font:900 56px/100px Inter;text-align:center">✓</div>'
              f'<div style="position:absolute;left:{80+i*470}px;width:450px;top:1000px;text-align:center;font:900 32px Inter;line-height:1.15">{t}</div>'
              for i, t in enumerate(["MAKAN TENGAH<br>HARI PERCUMA", "RUANG<br>MENUNGGU VIP"])) +
      cap("<b>MRL sahkan kejadian ni dan</b> <span class='k'>mohon maaf.</span>"))

# 07 M33 12:20
frame("07", "0:39–0:46", "BALIK: M33 12:20", "“Lepas tu, mereka naik tren M33, pukul dua belas dua puluh tengah hari, balik ke Kuala Terengganu.”",
      "Tiket kaca (boarding pass) slide dari kanan: M33 · 12:20 PTG · KOTA BHARU → KUALA TERENGGANU, potongan bergerigi. "
      "Peta kecil di bawah: anak panah biru balik KB → KT (stroke draw), KT jadi biru semula.",
      blob(BLUE, 540, 700, 480) + top(red=True) + kick("PERJALANAN BALIK") +
      '<div class="glass" style="left:70px;top:420px;width:940px;height:420px;border-color:rgba(91,140,255,.6)"></div>'
      f'<div style="position:absolute;left:120px;top:460px;font:900 28px Inter;letter-spacing:6px;color:{DIM}">TREN</div>'
      '<div style="position:absolute;left:120px;top:500px;font:900 120px Inter;line-height:1;letter-spacing:-3px">M33</div>'
      f'<div style="position:absolute;right:120px;top:460px;font:900 28px Inter;letter-spacing:6px;color:{DIM};text-align:right">BERLEPAS</div>'
      f'<div style="position:absolute;right:120px;top:500px;font:900 120px Inter;line-height:1;letter-spacing:-3px;color:{BLUE2}">12:20</div>'
      '<div style="position:absolute;left:100px;top:660px;width:880px;border-top:4px dashed rgba(255,255,255,.18)"></div>'
      '<div style="position:absolute;left:120px;top:700px;font:900 44px Inter;line-height:1.1">KOTA BHARU<br><span style="color:#5b8cff">→ KUALA TERENGGANU</span></div>' +
      peta(240, 880, 600, view=(470, 120, 300, 240), route=1.0) +
      f'<svg style="position:absolute;left:240px;top:880px" width="600" height="480" viewBox="470 120 300 240"><path d="M{kb["x"]+14} {kb["y"]+8} Q 640 180 {kt["x"]-8} {kt["y"]-14}" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="10 8"/><path d="M{kt["x"]-24} {kt["y"]-20}L{kt["x"]-8} {kt["y"]-14}L{kt["x"]-14} {kt["y"]-30}" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/></svg>' +
      cap("<b>naik tren</b> <span class='k'>M33,</span> <b>pukul 12:20</b>"))

# 08 SIASATAN
frame("08", "0:46–0:50", "PUNCA?", "“Punca sebenar? Siasatan teknikal sedang dijalankan.”",
      "Cincin biru dengan celah merah melukis diri, ‘?’ pop di tengah. Pill merah ‘PUNCA BELUM DIUMUMKAN’, pill biru ‘SIASATAN TEKNIKAL’.",
      blob(BLUE, 540, 700, 520) + top(red=True) + kick("PUNCA SEBENAR") +
      '<div class="glass" style="left:110px;top:420px;width:860px;height:760px"></div>'
      f'<svg style="position:absolute;left:340px;top:500px" width="400" height="400" viewBox="0 0 400 400"><circle cx="200" cy="200" r="170" fill="none" stroke="{BLUE}" stroke-width="26" stroke-dasharray="900 168" transform="rotate(-60 200 200)" style="filter:drop-shadow(0 0 18px {BLUE})"/>'
      f'<circle cx="200" cy="200" r="170" fill="none" stroke="{RED}" stroke-width="26" stroke-dasharray="120 948" stroke-dashoffset="-940" transform="rotate(-60 200 200)"/></svg>'
      '<div class="c" style="top:580px;font:900 220px Inter;line-height:1">?</div>'
      f'<div class="c" style="top:950px">{pill("SIASATAN TEKNIKAL", "pb")}</div>'
      f'<div class="c" style="top:1060px">{pill("PUNCA BELUM DIUMUMKAN", "pr")}</div>' +
      cap("<span class='k'>Siasatan teknikal</span> <b>sedang dijalankan.</b>"))

# 09 A/B
frame("09", "0:50–0:56", "ENDING: PILIH", "“Baru dua hari dah ada masalah. Biasa untuk sistem baru… atau patut lebih bersedia?”",
      "Pill ‘HARI KE-3 OPERASI’ di atas. Kad A biru masuk pada ‘biasa untuk sistem baru’, kad B merah pada ‘lebih bersedia’. "
      "Akhir: pill putih ‘KAU RASA A ATAU B? KOMEN ↓’ (teks sahaja).",
      blob(BLUE, 300, 600, 440, .5) + blob(RED, 800, 1000, 440, .5) + top(red=True) + kick("PERSOALANNYA…") +
      f'<div class="c" style="top:390px">{pill("BARU 2 HARI BEROPERASI", "pw", "font-size:28px;padding:16px 30px")}</div>'
      f'<div class="glass" style="left:60px;top:500px;width:960px;height:300px;border-color:rgba(91,140,255,.7);box-shadow:0 0 70px rgba(47,107,255,.3)"></div>'
      f'<div style="position:absolute;left:110px;top:595px;width:110px;height:110px;border-radius:50%;background:{BLUE};box-shadow:0 0 0 5px #fff;font:900 60px/110px Inter;text-align:center">A</div>'
      '<div style="position:absolute;left:260px;top:580px;font:900 64px Inter;line-height:1.05;letter-spacing:-1px">BIASA,<br>SISTEM BARU?</div>'
      f'<div class="glass" style="left:60px;top:840px;width:960px;height:300px;border-color:rgba(229,72,77,.7);box-shadow:0 0 70px rgba(229,72,77,.3)"></div>'
      f'<div style="position:absolute;left:110px;top:935px;width:110px;height:110px;border-radius:50%;background:{RED};box-shadow:0 0 0 5px #fff;font:900 60px/110px Inter;text-align:center">B</div>'
      '<div style="position:absolute;left:260px;top:920px;font:900 64px Inter;line-height:1.05;letter-spacing:-1px">PATUT LEBIH<br>BERSEDIA?</div>'
      f'<div class="c" style="top:1210px">{pill("KAU RASA A ATAU B? KOMEN ↓", "pw")}</div>' +
      cap("<b>atau patut</b> <span class='r'>lebih bersedia?</span>"))

cells = "".join(
    f'<div class="cell"><div class="wrap"><div class="f">{b}</div></div><div class="no">{no} · {t} · {ti}</div>'
    f'<div class="vo">{vo}</div><div class="fx">{fx}</div></div>' for no, t, ti, vo, fx, b in F)
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<h1>STORYBOARD v1: "Pintu Tak Buka" · style MERAH BIRU</h1>
<div class="sub">Ikut rupa video <b>SARA / Bersatu</b> (merah biru explainer): latar hitam cahaya biru, grid halus, <b>biru, merah, hitam, putih sahaja</b>, kad kaca, pill, satu nombor besar setiap babak, kapsyen satu baris di tengah bawah. 1080×1920 · ±55 s (masa sebenar ikut VO).<br>
<b>Untuk topik ni:</b> <span style="color:#5b8cff">biru = ECRL / perjalanan biasa / bantuan</span>, <span style="color:#e5484d">merah = pintu rosak / terlepas stesen</span> · <b>peta Semenanjung</b> dengan laluan ECRL dilukis dan titik tren bergerak (babak 2, 3, 5, 7; kedudukan stesen anggaran) · pill atas kanan ‘● ME32 · 9.54 PG’ bertukar merah ‘● 15 TERLEPAS’ di babak 4 · ending: pilih A/B dan komen.</div>
<div class="grid">{cells}</div></body></html>"""
open(f"{ROOT}/boards/storyboard.html", "w").write(html)
print("ok", len(F), "frames")
