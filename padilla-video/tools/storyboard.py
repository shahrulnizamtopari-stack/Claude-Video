"""Storyboard for "Paling Keji?" in the MERAH BIRU look. Frames authored at 1080x1920, shown at 0.375.
python3 tools/storyboard.py -> boards/storyboard.html ; node boards/shot.cjs boards/storyboard.html boards/storyboard.png 1.6"""
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLUE, BLUE2, RED, WHITE, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"
MAP = json.load(open(f"{ROOT}/assets/geo/map.json"))
CSS = r"""
:root{--blue:#2f6bff;--blue2:#5b8cff;--red:#e5484d;--ink:#eef0ff;--dim:#8a93ad;--dim2:#5b6582}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0a0d16;font-family:Inter,sans-serif;color:var(--ink);padding:40px;width:1820px}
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
def top():
    return ('<div class="top"><i></i>SABAH 2026 · ISU SEMASA</div>'
            '<div class="clock" style="background:rgba(229,72,77,.18);border:2px solid rgba(229,72,77,.7)">● 15 TAHUN</div>')
def blob(col, x, y, r, a=.55):
    return f'<div class="blob" style="left:{x-r}px;top:{y-r}px;width:{2*r}px;height:{2*r}px;background:radial-gradient(circle,{col} 0,transparent 68%);opacity:{a}"></div>'
def kick(t, y=318): return f'<div class="kick" style="top:{y}px">{t}</div>'
def cap(h): return f'<div class="cap">{h}</div>'
def pill(t, cls="pw", extra=""): return f'<span class="pill {cls}" style="{extra}">{t}</span>'
def portrait(x, y, size, ring=RED):
    return (f'<div class="por" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;box-shadow:0 0 0 {size//40}px {ring},0 0 {size//3}px {ring}88">'
            f'<img src="../assets/photos/padilla-sq.jpg"></div>')
def person(x, y, s=1.0, col=DIM2):
    return (f'<svg style="position:absolute;left:{x}px;top:{y}px" width="{160*s:.0f}" height="{200*s:.0f}" viewBox="0 0 160 200">'
            f'<circle cx="80" cy="58" r="40" fill="{col}"/><path d="M8 200c4-62 32-88 72-88s68 26 72 88" fill="{col}"/></svg>')
def check(x, y, s=70, red=False):
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{s}px;height:{s}px;border-radius:50%;background:{RED if red else BLUE};'
            f'box-shadow:0 0 0 4px #fff;font:900 {s//2}px Inter;line-height:{s}px;text-align:center">{"✕" if red else "✓"}</div>')

SH, POI = MAP["shapes"], MAP["poi"]
def peta(x, y, w, view=None, sabah=BLUE, boat=False, claim=False, pins=()):
    vb = view or (0, 0, MAP["w"], MAP["h"]); h = w * vb[3] / vb[2]; sc = vb[2] / w
    s = (f'<path d="{SH["indo"]}" fill="#0c1226" stroke="rgba(255,255,255,.12)" stroke-width="{1.5*sc:.2f}"/>'
         f'<path d="{SH["ph"]}" fill="#0c1226" stroke="rgba(255,255,255,.22)" stroke-width="{1.5*sc:.2f}"/>'
         f'<path d="{SH["sabah"]}" fill="#16224a" stroke="{BLUE2}" stroke-width="{3*sc:.2f}" style="filter:drop-shadow(0 0 {8*sc:.1f}px {BLUE})"/>')
    if claim:
        s += (f'<path d="M{POI["jolo"][0]} {POI["jolo"][1]} Q 560 200 {POI["sandakan"][0]+20} {POI["sandakan"][1]}" fill="none" stroke="{RED}" '
              f'stroke-width="{6*sc:.1f}" stroke-dasharray="{18*sc:.0f} {12*sc:.0f}" style="filter:drop-shadow(0 0 {8*sc:.1f}px {RED})"/>')
    if boat:
        a, b = POI["sitangkai"], POI["tgbatu"]
        s += (f'<path d="M{a[0]} {a[1]} Q {a[0]-10} {b[1]+40} {b[0]+8} {b[1]+6}" fill="none" stroke="#fff" stroke-width="{4*sc:.1f}" stroke-dasharray="{10*sc:.0f} {8*sc:.0f}"/>')
    for p in pins:
        px, py = POI[p]; col = RED if p in ("tgbatu", "jolo") else "#fff"
        s += f'<circle cx="{px}" cy="{py}" r="{9*sc:.1f}" fill="{col}" style="filter:drop-shadow(0 0 {10*sc:.1f}px {col})"/>'
        if p == "tgbatu": s += f'<circle cx="{px}" cy="{py}" r="{26*sc:.1f}" fill="none" stroke="{RED}" stroke-width="{4*sc:.1f}" opacity=".7"/>'
    return f'<svg style="position:absolute;left:{x}px;top:{y}px" width="{w}" height="{h:.0f}" viewBox="{" ".join(map(str, vb))}">{s}</svg>'
def lab(t, x, y, col=WHITE, size=28, right=False):
    return f'<div style="position:absolute;{"right" if right else "left"}:{x}px;top:{y}px;font:900 {size}px Inter;line-height:1;letter-spacing:5px;color:{col};white-space:nowrap">{t}</div>'

F = []
def frame(no, t, title, vo, fx, body): F.append((no, t, title, vo, fx, body))

# 01 HOOK
frame("01", "0:00–0:05", "HOOK", "“Seorang senator Filipina tulis dalam Bahasa Melayu… dan panggil Malaysia ‘paling keji’.”",
      "Frame 0 = thumbnail. Potret Padilla (kelabu, cincin merah) pop. Kad petikan kaca naik: ‘…perbuatan <u>paling keji</u> dan menghina pada tahun ini’, "
      "sapuan merah atas ‘paling keji’ tepat pada perkataan itu (hit). Pill putih ‘SENATOR ROBIN PADILLA · 18 DIS’.",
      blob(BLUE, 540, 560, 480) + blob(RED, 540, 1150, 420, .45) + top() + kick("FILIPINA · DALAM BAHASA MELAYU") +
      portrait(370, 400, 340) +
      f'<div class="c" style="top:780px">{pill("SENATOR ROBIN PADILLA", "pw")}</div>'
      '<div class="glass" style="left:80px;top:890px;width:920px;height:380px"></div>'
      f'<div style="position:absolute;left:120px;top:880px;font:900 150px Inter;color:{BLUE};line-height:1">“</div>'
      f'<div style="position:absolute;left:150px;top:980px;width:780px;font:700 50px Inter;line-height:1.3;color:{WHITE}">…perbuatan <span style="background:{RED};padding:0 10px;border-radius:8px">paling keji</span> dan menghina pada tahun ini</div>'
      f'<div style="position:absolute;left:150px;top:1200px;font:700 26px Inter;color:{DIM};letter-spacing:3px">FACEBOOK · 18 DIS 2026</div>' +
      cap("<b>dan panggil Malaysia</b> <span class='r'>“paling keji”.</span>"))

# 02 KES
frame("02", "0:05–0:11", "PETA: TANJUNG BATU", "“Puncanya, lapan Disember, tujuh lelaki dari Tawi-Tawi ditahan di perairan Lahad Datu.”",
      "Peta: Sabah biru bercahaya, Filipina & Indonesia gelap. Titik putih Sitangkai, garis putus bot bergerak ke Tanjung Batu, pin merah berdenyut (pop). "
      "‘7’ merah gergasi pop atas kiri, pill ‘8 DIS 2026’.",
      blob(BLUE, 600, 800, 520) + top() + kick("8 DIS 2026 · PERAIRAN SABAH") +
      peta(0, 520, 1080, view=(250, 230, 600, 400), boat=True, pins=("lahaddatu", "tgbatu", "sitangkai")) +
      lab("SABAH", 120, 620, BLUE2, 34) + lab("LAHAD DATU", 1080-((POI["lahaddatu"][0]-250)*1.8+30), 520+(POI["lahaddatu"][1]-230)*1.8+30, WHITE, 26, right=True) +
      lab("TANJUNG BATU", (POI["tgbatu"][0]-250)*1.8-40, 520+(POI["tgbatu"][1]-230)*1.8-70, RED, 26) +
      lab("SITANGKAI", (POI["sitangkai"][0]-250)*1.8+20, 520+(POI["sitangkai"][1]-230)*1.8+24, DIM, 24) +
      lab("TAWI-TAWI · PH", 760, 1130, DIM, 26) +
      f'<div style="position:absolute;left:640px;top:420px;font:900 200px Inter;line-height:.9;color:{RED};text-shadow:0 0 80px rgba(229,72,77,.5)">7</div>'
      f'<div style="position:absolute;left:770px;top:450px;font:900 34px Inter;line-height:1.1;color:#fff">LELAKI<br><span style="color:{DIM}">DITAHAN</span></div>' +
      cap("<b>tujuh lelaki dari</b> <span class='r'>Tawi-Tawi</span> <b>ditahan</b>"))

# 03 SENJATA
rows = [("PISTOL", "TAURUS · COLT · GLOCK"), ("RAIFAL", "GALIL ACE · BUSHMASTER"), ("RAIFAL", "COLT AR-15"), ("+", "PELURU & PERALATAN")]
frame("03", "0:11–0:16", "DALAM BOT", "“Dalam bot mereka: pistol Glock, Colt, dan raifal termasuk AR-15.”",
      "Empat baris kaca meluncur dari kiri satu per satu, setiap satu bunyi pop. Pill merah kiri (jenis), nama senjata putih. "
      "Nota kecil: ‘*bilangan tidak didedahkan’. Tiada gambar senjata sebenar, hanya teks.",
      blob(RED, 540, 800, 460, .45) + top() + kick("APA ADA DALAM BOT") +
      "".join(f'<div class="glass" style="left:70px;top:{430+i*170}px;width:940px;height:140px"></div>'
              f'<div style="position:absolute;left:110px;top:{430+i*170+40}px">{pill(a, "pr" if a != "+" else "pw")}</div>'
              f'<div style="position:absolute;left:{330 if a!="+" else 210}px;top:{430+i*170+48}px;font:900 42px Inter;line-height:1;color:#fff;letter-spacing:1px">{b}</div>'
              for i, (a, b) in enumerate(rows)) +
      f'<div class="c" style="top:1140px;font:700 28px Inter;color:{DIM2}">*bilangan senjata tidak didedahkan · sumber: The Star</div>' +
      cap("<b>dan raifal termasuk</b> <span class='r'>AR-15.</span>"))

# 04 HUKUMAN
bars = [(10, "AKTA SENJATA API\\n(PENALTI LEBIH BERAT)"), (4, "AKTA SENJATA\\n1960"), (1, "IMIGRESEN\\n(MASUK HARAM)")]
bh = "".join(f'<div style="position:absolute;left:{110+i*200}px;top:{1080-v*52}px;width:150px;height:{v*52}px;border-radius:14px 14px 4px 4px;background:{[BLUE,BLUE2,RED][i] if False else (RED if i==0 else BLUE)};box-shadow:0 0 30px {(RED if i==0 else BLUE)}66"></div>'
             f'<div style="position:absolute;left:{110+i*200}px;top:{1080-v*52-66}px;width:150px;text-align:center;font:900 54px Inter;line-height:1">{v}</div>'
             f'<div style="position:absolute;left:{90+i*200}px;top:1100px;width:190px;text-align:center;font:900 18px Inter;line-height:1.3;letter-spacing:1px;color:{DIM}">{t.replace(chr(92)+"n","<br>")}</div>'
             for i, (v, t) in enumerate(bars))
frame("04", "0:16–0:25", "15 TAHUN", "“Semua mengaku salah. Sepuluh tahun, tambah empat, tambah satu. Lima belas tahun seorang. Lima orang disebat dua puluh empat kali.”",
      "Bar tumbuh satu-satu pada ‘sepuluh’, ‘empat’, ‘satu’ (tik). Pada ‘lima belas’ nombor 15 di kanan mengira 0→15 (ching + hit). "
      "Pill merah ‘24 SEBATAN × 5 ORANG’ pop; pill kecil ‘2 DIKECUALIKAN (UMUR)’.",
      blob(RED, 760, 760, 420, .5) + blob(BLUE, 300, 700, 360) + top() + kick("MAHKAMAH SESYEN LAHAD DATU · 17 DIS") +
      f'<div class="c" style="top:410px">{pill("7 / 7 MENGAKU SALAH", "pw")}</div>' + bh +
      f'<div style="position:absolute;left:720px;top:620px;width:320px;text-align:center"><div class="big" style="color:{RED};font-size:220px;text-shadow:0 0 80px rgba(229,72,77,.5)">15</div>'
      f'<div style="font:900 40px Inter;letter-spacing:6px;margin-top:10px">TAHUN</div><div style="font:700 28px Inter;color:{DIM};margin-top:8px">SEORANG</div></div>'
      f'<div class="c" style="top:1200px">{pill("24 SEBATAN × 5 ORANG", "pr")}</div>'
      f'<div class="c" style="top:1300px;font:700 28px Inter;color:{DIM}">2 dikecualikan sebab umur</div>' +
      cap("<span class='r'>Lima belas tahun</span> <b>seorang.</b>"))

# 05 RAYUAN
frame("05", "0:25–0:31", "RAYUAN TAWI-TAWI", "“Tawi-Tawi kata bot mereka hanyut. Dua daripadanya dilaporkan polis Filipina.”",
      "Kad kaca petikan Gabenor Tawi-Tawi ‘bot hanyut, dibawa arus’ dengan ikon ombak biru. Bawah: 7 ikon orang kelabu; 2 bertukar merah "
      "dengan pill ‘POLIS?’ pada ‘polis Filipina’. Nota ‘*dilaporkan media, belum disahkan’.",
      blob(BLUE, 540, 640, 480) + top() + kick("VERSI FILIPINA") +
      '<div class="glass" style="left:80px;top:420px;width:920px;height:330px"></div>'
      f'<div style="position:absolute;left:120px;top:410px;font:900 150px Inter;color:{BLUE};line-height:1">“</div>'
      f'<div style="position:absolute;left:150px;top:500px;width:780px;font:900 64px Inter;line-height:1.15">Bot <span style="color:{BLUE2}">hanyut</span>,<br>dibawa arus.</div>'
      f'<div style="position:absolute;left:150px;top:680px;font:700 26px Inter;color:{DIM};letter-spacing:3px">GABENOR TAWI-TAWI · 17 DIS</div>' +
      "".join(person(70 + i * 135, 880, .8, RED if i in (0, 1) else DIM2) for i in range(7)) +
      f'<div style="position:absolute;left:100px;top:1060px">{pill("POLIS FILIPINA?", "pr")}</div>'
      f'<div style="position:absolute;left:100px;top:1160px;font:700 28px Inter;color:{DIM}">*dilaporkan media, belum disahkan</div>' +
      cap("<b>Dua daripadanya dilaporkan</b>"))

# 06 PADILLA
frame("06", "0:31–0:38", "DIPERTIKAIKAN?", "“Tapi Padilla kata perairan tu dipertikaikan. Senator sama yang Mac lalu gesa Filipina tuntut semula Sabah.”",
      "Peta penuh Sabah + Sulu. Garis putus merah merayap dari Jolo ke Sabah (whoosh), Sabah berkelip merah sekejap. "
      "Pill merah ‘DIPERTIKAIKAN?’; potret kecil Padilla atas kanan; tag putih ‘MAC 2026: GESA TUNTUT SABAH’.",
      blob(RED, 760, 700, 420, .4) + blob(BLUE, 300, 900, 420) + top() + kick("KATA PADILLA") +
      peta(0, 470, 1080, view=(0, 150, 1000, 560), claim=True, pins=("jolo", "lahaddatu")) +
      lab("SABAH", 160, 760, BLUE2, 40) + lab("SULU · PH", 90, 610, DIM, 28, right=True) +
      portrait(70, 400, 180) +
      f'<div style="position:absolute;left:330px;top:620px">{pill("DIPERTIKAIKAN?", "pr")}</div>'
      f'<div class="c" style="top:1180px">{pill("MAC 2026 · GESA TUNTUT SABAH", "pw")}</div>' +
      cap("<b>Padilla kata perairan tu</b> <span class='r'>dipertikaikan.</span>"))

# 07 FAKTA
tiles = ["LAHAD DATU", "SABAH", "MALAYSIA"]
frame("07", "0:38–0:46", "HAKIKATNYA", "“Hakikatnya, Lahad Datu dalam Sabah. Sabah dalam Malaysia sejak 1963. Mahkamah cuma jalankan undang-undang.”",
      "Blob merah padam, biru penuh. Tiga jubin bersambung dengan anak panah ‘dalam’, ✓ biru pop setiap satu. "
      "‘1963’ biru mengira dari 1900. Pill putih ‘MAHKAMAH IKUT UNDANG-UNDANG’ pada ayat akhir.",
      blob(BLUE, 540, 760, 560, .65) + top() + kick("HAKIKATNYA") +
      "".join(f'<div class="glass" style="left:{60+i*330}px;top:430px;width:300px;height:200px"></div>'
              f'<div style="position:absolute;left:{60+i*330}px;top:510px;width:300px;text-align:center;font:900 36px Inter;line-height:1">{t}</div>'
              + check(60 + i * 330 + 115, 395, 70) + (f'<div style="position:absolute;left:{60+i*330+300}px;top:515px;width:30px;text-align:center;font:900 30px Inter;color:{DIM}">›</div>' if i < 2 else "")
              for i, t in enumerate(tiles)) +
      f'<div class="c" style="top:700px;font:900 34px Inter;letter-spacing:8px;color:{DIM}">DALAM MALAYSIA SEJAK</div>'
      f'<div class="c big" style="top:770px;color:{BLUE2};font-size:230px;text-shadow:0 0 80px rgba(47,107,255,.6)">1963</div>'
      f'<div class="c" style="top:1060px">{pill("MAHKAMAH IKUT UNDANG-UNDANG", "pb")}</div>' +
      cap("<b>Sabah dalam Malaysia</b> <span class='k'>sejak 1963.</span>"))

# 08 ENDING
frame("08", "0:46–0:52", "KORANG RASA?", "“Korang rasa: hukuman ni adil… atau terlalu berat? Komen kat bawah.”",
      "Dua kad A/B pop berselang. A biru ‘ADIL’ (✓), B merah ‘TERLALU BERAT’. Teks ‘KAU RASA A ATAU B? KOMEN ↓’ berdenyut. "
      "Pill atas kanan kekal ‘● 15 TAHUN’.",
      blob(BLUE, 300, 760, 420) + blob(RED, 780, 760, 420, .45) + top() + kick("15 TAHUN + SEBATAN") +
      f'<div class="glass" style="left:70px;top:440px;width:450px;height:520px;border-color:{BLUE};box-shadow:0 0 50px rgba(47,107,255,.4)"></div>'
      f'<div class="glass" style="left:560px;top:440px;width:450px;height:520px;border-color:{RED};box-shadow:0 0 50px rgba(229,72,77,.35)"></div>'
      f'<div style="position:absolute;left:70px;top:500px;width:450px;text-align:center;font:900 150px Inter;line-height:1;color:{BLUE2}">A</div>'
      f'<div style="position:absolute;left:560px;top:500px;width:450px;text-align:center;font:900 150px Inter;line-height:1;color:{RED}">B</div>'
      f'<div style="position:absolute;left:70px;top:720px;width:450px;text-align:center;font:900 56px Inter;line-height:1.1">ADIL</div>'
      f'<div style="position:absolute;left:560px;top:720px;width:450px;text-align:center;font:900 56px Inter;line-height:1.1">TERLALU<br>BERAT</div>'
      f'<div style="position:absolute;left:70px;top:870px;width:450px;text-align:center;font:700 26px Inter;color:{DIM}">undang-undang tetap</div>'
      f'<div style="position:absolute;left:560px;top:870px;width:450px;text-align:center;font:700 26px Inter;color:{DIM}">mereka kata hanyut</div>'
      f'<div class="c" style="top:1060px;font:900 52px Inter;letter-spacing:2px">KAU RASA A ATAU B?</div>'
      f'<div class="c" style="top:1150px">{pill("KOMEN ↓", "pw")}</div>' +
      cap("<b>adil… atau</b> <span class='r'>terlalu berat?</span>"))

cells = "".join(f'<div class="cell"><div class="wrap"><div class="f">{b}</div></div><div class="no">{no} · {t} · {ti}</div>'
                f'<div class="vo">{vo}</div><div class="fx">{fx}</div></div>' for no, t, ti, vo, fx, b in F)
html = (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
        '<h1>STORYBOARD v1: "Paling Keji?" · style MERAH BIRU</h1>'
        '<div class="sub">Rupa SARA / ECRL: latar hitam cahaya biru, grid halus, <b>biru, merah, hitam, putih sahaja</b>, kad kaca, pill, satu nombor besar setiap babak, kapsyen satu baris. 1080×1920 · ±50 s (ikut VO).<br>'
        '<b>Topik:</b> <span style="color:#5b8cff">biru = Malaysia / undang-undang</span>, <span style="color:#e5484d">merah = senjata, hukuman, tuduhan Padilla</span> · '
        'peta Sabah + Tawi-Tawi (babak 2, 6) · pill atas kanan ‘● 15 TAHUN’ · potret Padilla kelabu (Wikimedia) · poster “AI content” Mayor Odet tak diguna · ending A/B komen.</div>'
        f'<div class="grid" style="grid-template-columns:repeat(4,405px)">{cells}</div></body></html>')
open(f"{ROOT}/boards/storyboard.html", "w").write(html)
print("frames", len(F))
