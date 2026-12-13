"""Storyboard for "Bersatu Kosong" in the MERAH BIRU look. Frames are authored at 1080x1920 and shown at 0.375.
python3 tools/storyboard.py  -> boards/storyboard.html (render with boards/shot.cjs)"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = json.load(open(f"{ROOT}/assets/geo/map.json"))

BLUE, BLUE2, RED, WHITE, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"
PARTY = {"PAS": BLUE, "WAWASAN": WHITE, "PEJUANG": DIM, "GERAKAN": DIM2, "BERSATU": RED}
# state -> chapter holder after the 11 Dec 2026 reshuffle
AFTER = {"Perlis": "PAS", "Kedah": "PAS", "Kelantan": "PAS", "Terengganu": "PAS", "Pahang": "PAS", "Sabah": "PAS",
         "Selangor": "PAS", "Negeri Sembilan": "PAS", "Perak": "WAWASAN", "Melaka": "WAWASAN", "Johor": "WAWASAN",
         "Kuala Lumpur": "PEJUANG", "Putrajaya": "PEJUANG", "Labuan": "PEJUANG", "Pulau Pinang": "GERAKAN"}
TAGS = ["Perlis", "Kedah", "Pulau Pinang", "Perak", "Kelantan", "Terengganu", "Pahang", "Selangor", "Kuala Lumpur",
        "Negeri Sembilan", "Melaka", "Johor", "Sabah"]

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
    img = (f'<img src="../assets/photos/{name}-sq.jpg">' if name else
           f'<svg viewBox="0 0 100 100" width="100%" height="100%"><rect width="100" height="100" fill="#1d2948"/>'
           f'<circle cx="50" cy="40" r="19" fill="#33456f"/><path d="M12 100c4-26 18-36 38-36s34 10 38 36" fill="#33456f"/></svg>')
    t = f'<div class="tint" style="background:{tint}"></div>' if tint else ""
    sh = f"box-shadow:0 0 0 {max(4, size // 40)}px {ring}" + (f",0 0 {size // 3}px {ring}88" if glow else "")
    xm = (f'<svg style="position:absolute;left:{x}px;top:{y}px" width="{size}" height="{size}" viewBox="0 0 100 100">'
          f'<path d="M24 24L76 76M76 24L24 76" stroke="{RED}" stroke-width="9" stroke-linecap="round"/></svg>') if x_mark else ""
    return f'<div class="por" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;{sh}">{img}{t}</div>{xm}'

def malaysia(x, y, w, fills=None, tags=False, view=None, hi=None, sarawak_note=True):
    fills = fills or {}
    vb = view or (0, 0, MAP["w"], MAP["h"])
    h = w * vb[3] / vb[2]
    sc = vb[2] / w
    paths = []
    for n, s in MAP["states"].items():
        if view and n in ("Sabah", "Sarawak", "Labuan"):
            continue
        col = fills.get(n)
        if n == "Sarawak":
            paths.append(f'<path d="{s["d"]}" fill="rgba(255,255,255,.02)" stroke="rgba(255,255,255,.45)" stroke-width="{3*sc:.2f}" stroke-dasharray="{8*sc:.1f} {6*sc:.1f}"/>')
            continue
        fill = col or "#141c33"
        op = ".92" if col else "1"
        sw = 2 * sc
        stroke = "rgba(3,4,7,.9)" if col else "rgba(255,255,255,.16)"
        paths.append(f'<path d="{s["d"]}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw:.2f}"/>')
    if hi:
        s = MAP["states"][hi]
        paths.append(f'<path d="{s["d"]}" fill="none" stroke="{RED}" stroke-width="{5*sc:.2f}" style="filter:drop-shadow(0 0 {8*sc:.1f}px {RED})"/>')
    out = [f'<svg style="position:absolute;left:{x}px;top:{y}px;overflow:visible" width="{w}" height="{h:.0f}" viewBox="{" ".join(map(str, vb))}">'
           f'<g>{"".join(paths)}</g></svg>']
    if tags:
        for i, n in enumerate(TAGS, 1):
            s = MAP["states"][n]
            tx = x + (s["cx"] - vb[0]) / sc; ty = y + (s["cy"] - vb[1]) / sc
            out.append(f'<div style="position:absolute;left:{tx-24:.0f}px;top:{ty-24:.0f}px;width:48px;height:48px;border-radius:50%;'
                       f'background:{BLUE};box-shadow:0 0 0 4px #fff,0 0 24px {BLUE};font:900 24px/48px Inter;text-align:center">{i}</div>')
    if sarawak_note and not view:
        s = MAP["states"]["Sarawak"]
        tx = x + (s["cx"] - vb[0]) / sc; ty = y + (s["cy"] - vb[1]) / sc
        out.append(f'<div style="position:absolute;left:{tx-150:.0f}px;top:{ty-22:.0f}px;width:300px;text-align:center;font:900 24px Inter;letter-spacing:5px;color:{DIM}">SARAWAK · DITANGGUH</div>')
    return "".join(out)

def top(clock="13", red=False):
    st = ("background:rgba(229,72,77,.18);border:2px solid rgba(229,72,77,.7)" if red else
          "background:rgba(47,107,255,.16);border:2px solid rgba(91,140,255,.6)")
    txt = "● BERSATU 0/13" if red else "● 13 JAWATAN"
    return f'<div class="top"><i></i>PN 2026 · ISU SEMASA</div><div class="clock" style="{st}">{txt}</div>'

def blob(col, x, y, r, a=.55):
    return f'<div class="blob" style="left:{x-r}px;top:{y-r}px;width:{2*r}px;height:{2*r}px;background:radial-gradient(circle,{col} 0,transparent 68%);opacity:{a}"></div>'

def kick(t): return f'<div class="kick">{t}</div>'
def cap(h): return f'<div class="cap">{h}</div>'

F = []
def frame(no, t, title, vo, fx, body):
    F.append((no, t, title, vo, fx, body))

# 01 HOOK
frame("01", "0:00–0:03", "DULU", "“Dulu Bersatu yang menerajui Perikatan Nasional.”",
      "Frame 0 terus guna sebagai thumbnail (tiada fade). Potret Muhyiddin dalam bulatan, cincin biru menyala. "
      "Pill putih ‘BERSATU’ pop, kemudian pill biru ‘PENERAJU PN’. Blob biru di atas.",
      blob(BLUE, 540, 640, 520) + top() + kick("PERIKATAN NASIONAL · DULU") +
      portrait("muhyiddin", 310, 420, 460) +
      '<div class="c" style="top:960px"><span class="pill pw" style="font-size:44px;padding:24px 48px">BERSATU</span></div>'
      '<div class="c" style="top:1080px"><span class="pill pb">PENERAJU PN</span></div>' +
      cap("<b>Dulu Bersatu yang</b> <span class='k'>menerajui</span> PN."))

# 02 13 POSTS
frame("02", "0:03–0:10", "13 JAWATAN", "“Tapi hari ini, daripada 13 jawatan pengerusi PN negeri dan Wilayah Persekutuan, tahu berapa yang tinggal untuk Bersatu?”",
      "Nombor ‘13’ mengira 0→13 sambil tag biru 1–13 pop atas setiap negeri ikut giliran (‘tik’ setiap satu). "
      "Sarawak garis putus-putus ‘DITANGGUH’. Pada ‘Bersatu?’ pill putih ‘BERSATU: ?’ berdenyut.",
      blob(BLUE, 540, 500, 480) + top() + kick("PENGERUSI PN NEGERI + WP") +
      malaysia(60, 420, 960, tags=True) +
      '<div class="big" style="position:absolute;left:620px;width:400px;text-align:center;top:470px">13</div>'
      '<div style="position:absolute;left:620px;width:400px;text-align:center;top:680px"><span class="pill pw">BERSATU: ?</span></div>' +
      cap("<b>tahu berapa yang tinggal untuk</b> <span class='r'>Bersatu?</span>"))

# 03 KOSONG
frame("03", "0:10–0:11", "KOSONG", "“Kosong!”",
      "Hentam: blob jadi merah, nombor 13 jatuh ke ‘0’ merah gergasi dengan gegar skrin + bunyi hit. "
      "Pill di atas kanan bertukar merah ‘● BERSATU 0/13’ dan kekal sampai habis (macam ‘19 HARI LAGI’ dalam SARA).",
      blob(RED, 540, 760, 560, .6) + top(red=True) + kick("JAWATAN UNTUK BERSATU") +
      f'<div class="c" style="top:470px;font:900 560px Inter;line-height:.85;letter-spacing:-20px;color:{RED};text-shadow:0 0 80px rgba(229,72,77,.5)">0</div>'
      '<div class="c" style="top:1010px"><span class="pill pr" style="font-size:44px;padding:24px 52px">KOSONG</span></div>' +
      cap("<span class='r'>Kosong!</span>"))

# 04 4 DROPPED
ROWS = [("azmin", "AZMIN ALI", "SELANGOR", "DIGUGURKAN"), ("peja", "PEJA", "PERAK", "DIGUGURKAN"),
        (None, "SAHRUDDIN JAMAL", "JOHOR", "DIGUGURKAN"), ("radzi", "RADZI JIDIN", "MELAKA + WP", "×2")]
rows = ""
for i, (ph, nm, st, pl) in enumerate(ROWS):
    y = 520 + i * 170
    rows += (f'<div class="glass" style="left:60px;top:{y}px;width:960px;height:146px"></div>' +
             portrait(ph, 84, y + 17, 112, ring=RED, glow=False) +
             f'<div style="position:absolute;left:226px;top:{y+30}px;font:900 46px Inter;letter-spacing:-1px">{nm}</div>'
             f'<div style="position:absolute;left:228px;top:{y+88}px;font:900 26px Inter;letter-spacing:5px;color:{DIM}">PENGERUSI PN {st}</div>'
             f'<div style="position:absolute;right:88px;top:{y+44}px"><span class="pill pr" style="font-size:{26 if len(pl)>3 else 34}px;padding:16px 26px">{pl}</span></div>')
frame("04", "0:11–0:24", "4 DIGUGURKAN", "“Hari ini, 4 nama besar Bersatu digugurkan serentak. Azmin Ali di Selangor, Peja di Perak, Sahruddin Jamal di Johor, dan Radzi Jidin pula kehilangan 2 jawatan sekaligus di Melaka dan Wilayah Persekutuan.”",
      "‘4’ mengira di atas. Baris kaca slide masuk dari kiri tepat pada setiap nama, potret hitam-putih dengan cincin merah, "
      "pill merah ‘DIGUGURKAN’ hentak masuk (bunyi cop). Radzi: pill ‘×2’ pop dua kali. Sahruddin tiada foto bebas: siluet.",
      blob(RED, 900, 1100, 480, .45) + blob(BLUE, 200, 380, 420, .5) + top(red=True) + kick("DIGUGURKAN SERENTAK") +
      f'<div class="c big" style="top:370px;font-size:130px;color:{RED}">4 <span style="font-size:60px;letter-spacing:0;color:#fff">NAMA BESAR</span></div>' +
      rows + cap("<b>kehilangan</b> <span class='r'>2 jawatan</span> sekaligus"))

# 05 PERAK
PEN = (0, 0, 560, 600)
frame("05", "0:24–0:27", "SIAPA GANTI?", "“Tapi tunggu, tahu siapa yang ambil alih tempat Peja di Perak?”",
      "Zoom masuk ke Semenanjung, Perak bergaris merah menyala. Potret Peja dalam Perak dipangkah merah, "
      "lalu pudar. Pill putih ‘?’ besar berdenyut (bunyi ‘tunggu’ jeda sekejap sebelum jawapan).",
      blob(BLUE, 540, 640, 520) + top(red=True) + kick("PERAK · SIAPA GANTI?") +
      malaysia(140, 400, 800, view=PEN, hi="Perak") +
      portrait("peja", 260, 640, 190, ring=RED, glow=False, x_mark=True) +
      '<div class="c" style="top:1310px"><span class="pill pw" style="font-size:60px;padding:22px 64px">?</span></div>' +
      cap("<b>siapa yang ambil alih tempat</b> <span class='k'>Peja?</span>"))

# 06 HAMZAH
frame("06", "0:27–0:31", "HAMZAH", "“Hamzah Zainudin! Individu yang pernah dipecat daripada Bersatu sendiri.”",
      "Potret Hamzah pop besar (scale 1.5→1, bunyi hit), cincin putih (warna Wawasan). Pill putih ‘PRESIDEN WAWASAN’. "
      "Kad petikan kaca naik: perkataan ‘dipecat’ disapu merah. Blob merah masuk dari bawah.",
      blob(BLUE, 540, 560, 480) + blob(RED, 540, 1250, 420, .45) + top(red=True) + kick("PENGERUSI PN PERAK · BARU") +
      portrait("hamzah", 330, 400, 420, ring="#fff") +
      '<div class="c" style="top:870px;font:900 84px Inter;letter-spacing:-2px">HAMZAH ZAINUDIN</div>'
      '<div class="c" style="top:990px"><span class="pill pw">PRESIDEN WAWASAN</span></div>'
      f'<div class="glass" style="left:110px;top:1110px;width:860px;height:200px"></div>'
      f'<div class="c" style="top:1140px;font:900 90px Inter;color:{BLUE2};line-height:.8">“</div>'
      f'<div class="c" style="top:1210px;font:700 44px Inter">Pernah <span style="color:{RED};font-weight:900">dipecat</span> daripada Bersatu</div>' +
      cap("<b>pernah</b> <span class='r'>dipecat</span> daripada Bersatu"))

# 07 MAP AFTER
fills = {n: PARTY[p] for n, p in AFTER.items()}
tiles = ""
for i, (p, n) in enumerate([("PAS", 8), ("WAWASAN", 3), ("PEJUANG", 1), ("GERAKAN", 1)]):
    x = 60 + i * 246
    col = PARTY[p]
    tiles += (f'<div class="glass" style="left:{x}px;top:1180px;width:222px;height:200px;border-radius:28px"></div>'
              f'<div style="position:absolute;left:{x}px;top:1205px;width:222px;text-align:center;font:900 96px Inter;color:{col}">{n}</div>'
              f'<div style="position:absolute;left:{x}px;top:1320px;width:222px;text-align:center;font:900 24px Inter;letter-spacing:4px;color:{DIM}">{p}</div>')
frame("07", "0:31–0:38", "PETA BARU", "“Sekarang, PAS menguasai 8 jawatan pengerusi, Wawasan dapat 3. Pejuang dan Gerakan masing-masing satu.”",
      "Negeri berwarna ikut parti tepat pada sebutan: 8 biru (PAS) satu demi satu dengan tik, 3 putih (Wawasan), WP kelabu "
      "(Pejuang), Pulau Pinang kelabu gelap (Gerakan). Empat jubin kaca di bawah, nombor mengira.",
      blob(BLUE, 540, 640, 520) + top(red=True) + kick("SELEPAS ROMBAKAN") +
      malaysia(120, 390, 840, fills=fills) + tiles +
      cap("<span class='k'>PAS</span> <b>menguasai 8 jawatan,</b>"))

# 08 BARS
bars = ""
for i, (p, n) in enumerate([("PAS", 8), ("WAWASAN", 3), ("PEJUANG", 1), ("GERAKAN", 1), ("BERSATU", 0)]):
    x = 90 + i * 186; col = PARTY[p]; h = n * 72; base = 1130
    if n:
        bars += f'<div style="position:absolute;left:{x}px;top:{base-h}px;width:140px;height:{h}px;border-radius:18px 18px 6px 6px;background:{col};box-shadow:0 0 40px {col}55"></div>'
    else:
        bars += f'<div style="position:absolute;left:{x}px;top:{base-60}px;width:140px;height:60px;border-radius:18px;border:4px dashed {RED}"></div>'
    bars += (f'<div style="position:absolute;left:{x-20}px;top:{base-h-(140 if n else 210)}px;width:180px;text-align:center;font:900 {110 if not n else 80}px Inter;color:{RED if not n else "#fff"}">{n}</div>'
             f'<div style="position:absolute;left:{x-30}px;top:{base+24}px;width:200px;text-align:center;font:900 24px Inter;letter-spacing:3px;color:{RED if not n else DIM}">{p}</div>')
frame("08", "0:38–0:40", "SATU PUN TAK ADA", "“Bersatu? Satu pun tak ada.”",
      "Bar naik dari bawah (PAS paling tinggi). Slot Bersatu kosong bergaris putus merah, ‘0’ merah pop dengan bunyi hit, blob merah.",
      blob(RED, 860, 1000, 460, .55) + blob(BLUE, 260, 600, 420, .5) + top(red=True) + kick("PENGERUSI IKUT PARTI") +
      bars + '<div class="c" style="top:1240px"><span class="pill pr">SATU PUN TAK ADA</span></div>' +
      cap("<span class='r'>Bersatu?</span> <b>Satu pun tak ada.</b>"))

# 09 STATUS
frame("09", "0:40–0:44", "BELUM MUKTAMAD", "“Walaupun status keahlian Bersatu dalam PN masih belum dimuktamadkan,”",
      "Kad kaca ‘STATUS KEAHLIAN’ naik. Cincin biru dengan celah merah (macam SARA) mengelilingi ‘?’. Pill merah "
      "‘BELUM MUKTAMAD’ berkelip perlahan. Nota kecil sumber di bawah.",
      blob(BLUE, 540, 700, 520) + top(red=True) + kick("BERSATU DALAM PN") +
      '<div class="glass" style="left:110px;top:420px;width:860px;height:760px"></div>'
      f'<div class="c" style="top:470px;font:900 30px Inter;letter-spacing:7px;color:{DIM}">STATUS KEAHLIAN</div>'
      f'<svg style="position:absolute;left:340px;top:560px" width="400" height="400" viewBox="0 0 400 400"><circle cx="200" cy="200" r="170" fill="none" stroke="{BLUE}" stroke-width="26" stroke-dasharray="900 168" transform="rotate(-60 200 200)" style="filter:drop-shadow(0 0 18px {BLUE})"/>'
      f'<circle cx="200" cy="200" r="170" fill="none" stroke="{RED}" stroke-width="26" stroke-dasharray="120 948" stroke-dashoffset="-940" transform="rotate(-60 200 200)"/></svg>'
      '<div class="c" style="top:640px;font:900 220px Inter;line-height:1">?</div>'
      '<div class="c" style="top:1010px"><span class="pill pr">BELUM MUKTAMAD</span></div>'
      f'<div class="c" style="top:1210px;font:700 26px Inter;color:{DIM2}">Bersatu masih parti komponen PN · sumber: FMT, Malaysiakini</div>' +
      cap("<b>masih</b> <span class='r'>belum dimuktamadkan,</span>"))

# 10 ENDING
frame("10", "0:44–0:53", "ENDING: PILIH", "“persoalannya sekarang, adakah ini sekadar rombakan biasa, ataupun cara paling halus untuk menunjukkan jalan keluar kepada Muhyiddin dan Bersatu?”",
      "Kad A biru ‘ROMBAKAN BIASA?’ masuk pada ‘rombakan biasa’, kad B merah ‘JALAN KELUAR?’ pada ‘jalan keluar’, dengan "
      "potret Muhyiddin dan anak panah keluar. Akhir: pill putih ‘KAU RASA A ATAU B? KOMEN ↓’ (tiada dalam VO, teks sahaja).",
      blob(BLUE, 300, 600, 440, .5) + blob(RED, 800, 1000, 440, .5) + top(red=True) + kick("PERSOALANNYA…") +
      f'<div class="glass" style="left:60px;top:400px;width:960px;height:270px;border-color:rgba(91,140,255,.6);box-shadow:0 0 60px rgba(47,107,255,.25)"></div>'
      f'<div style="position:absolute;left:110px;top:450px;width:110px;height:110px;border-radius:50%;background:{BLUE};box-shadow:0 0 0 5px #fff;font:900 60px/110px Inter;text-align:center">A</div>'
      '<div style="position:absolute;left:260px;top:450px;font:900 70px Inter;letter-spacing:-1px">ROMBAKAN<br>BIASA?</div>'
      f'<div class="glass" style="left:60px;top:710px;width:960px;height:400px;border-color:rgba(229,72,77,.7);box-shadow:0 0 70px rgba(229,72,77,.3)"></div>'
      f'<div style="position:absolute;left:110px;top:760px;width:110px;height:110px;border-radius:50%;background:{RED};box-shadow:0 0 0 5px #fff;font:900 60px/110px Inter;text-align:center">B</div>'
      '<div style="position:absolute;left:260px;top:760px;font:900 70px Inter;letter-spacing:-1px">JALAN<br>KELUAR?</div>' +
      portrait("muhyiddin", 700, 760, 200, ring=RED, glow=False) +
      f'<svg style="position:absolute;left:250px;top:960px" width="700" height="110" viewBox="0 0 700 110"><path d="M10 55H620" stroke="{RED}" stroke-width="14" stroke-linecap="round" stroke-dasharray="40 26"/><path d="M590 15L660 55L590 95" fill="none" stroke="{RED}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/></svg>'
      f'<div style="position:absolute;left:110px;top:990px;font:900 30px Inter;letter-spacing:6px;color:{RED}">EXIT</div>'
      '<div class="c" style="top:1210px"><span class="pill pw">KAU RASA A ATAU B? KOMEN ↓</span></div>' +
      cap("<b>jalan keluar kepada</b> <span class='r'>Muhyiddin?</span>"))

cells = "".join(
    f'<div class="cell"><div class="wrap"><div class="f">{b}</div></div><div class="no">{no} · {t} · {ti}</div>'
    f'<div class="vo">{vo}</div><div class="fx">{fx}</div></div>' for no, t, ti, vo, fx, b in F)
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<h1>STORYBOARD v1: "Bersatu Kosong" · style MERAH BIRU</h1>
<div class="sub">Ikut rupa video <b>SARA</b> (merah biru explainer): latar hitam cahaya biru, grid halus, <b>biru, merah, hitam, putih sahaja</b>, kad kaca, pill, satu nombor besar setiap babak, kapsyen satu baris di tengah bawah. 1080×1920 · 52.4 s ikut VO (tak diubah).<br>
<b>Tambahan untuk topik ni:</b> (1) <b>peta Malaysia</b> 13 negeri + WP, warna ikut parti: <span style="color:#5b8cff">PAS biru</span>, Wawasan putih, Pejuang kelabu, Gerakan kelabu gelap, <span style="color:#e5484d">Bersatu merah</span>; Sarawak garis putus ‘ditangguh’ · (2) <b>potret tokoh</b> dalam bulatan, hitam-putih supaya kekal 4 warna; cincin merah = digugurkan, putih = Wawasan · (3) pill <span style="color:#e5484d">● BERSATU 0/13</span> kekal di atas kanan selepas ‘Kosong!’ · (4) ending: pilih A/B dan komen.</div>
<div class="grid">{cells}</div></body></html>"""
open(f"{ROOT}/boards/storyboard.html", "w").write(html)
print("ok", len(F), "frames")
