"""Storyboard "Harga Mengundi" (MERAH BIRU) + SCRIPT.md, both from one scene list.
python3 tools/storyboard.py && node boards/shot.cjs boards/storyboard.html boards/storyboard.png 1.6"""
from sb_base import *

def blob(c, x, y, r, a=.55): return f'<div class="blob" style="left:{x-r}px;top:{y-r}px;width:{2*r}px;height:{2*r}px;background:radial-gradient(circle,{c} 0,transparent 68%);opacity:{a}"></div>'
def top(): return f'<div class="top"><i></i>PRU16 · ISU SEMASA</div><div class="clock" style="background:rgba(229,72,77,.18);border:2px solid rgba(229,72,77,.7)">● BUBAR?</div>'
def kick(t): return f'<div class="kick">{t}</div>'
def pill(t, c="pw", e=""): return f'<span class="pill {c}" style="{e}">{t}</span>'
def cen(y, h, st=""): return f'<div class="c" style="top:{y}px;{st}">{h}</div>'
def cap(h): return f'<div class="cap">{h}</div>'
def src(t, y=1240): return cen(y, t, "font:700 28px Inter;color:#8a93ad")
def glass(x, y, w, h, col=None):
    e = f"border-color:{col}b3;box-shadow:0 0 70px {col}4d" if col else ""
    return f'<div class="glass" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{e}"></div>'
def txt(x, y, t, size, col=WHITE, sp=-1): return f'<div style="position:absolute;left:{x}px;top:{y}px;font:900 {size}px Inter;line-height:1.05;letter-spacing:{sp}px;color:{col};white-space:nowrap">{t}</div>'
def disc(x, y, s, t, col): return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{s}px;height:{s}px;border-radius:50%;background:{col};box-shadow:0 0 0 5px #fff;font:900 {int(s*.55)}px/{s}px Inter;text-align:center">{t}</div>'
def ballot(x, y, w):
    return (f'<svg style="position:absolute;left:{x}px;top:{y}px" width="{w}" viewBox="0 0 400 330">'
            f'<g transform="rotate(-6 200 90)"><rect x="125" y="0" width="150" height="170" rx="10" fill="#eef0ff"/><path d="M165 60L235 130M235 60L165 130" stroke="{BLUE}" stroke-width="16" stroke-linecap="round"/></g>'
            f'<rect x="30" y="130" width="340" height="190" rx="20" fill="#0e1220" stroke="{BLUE2}" stroke-width="5"/><rect x="100" y="124" width="200" height="14" rx="7" fill="{BLUE2}"/>'
            f'<text x="200" y="245" text-anchor="middle" font-family="Inter" font-weight="900" font-size="52" fill="#fff">PRU16</text></svg>')
def side(name, col, rows):
    o = portrait(name, 390, 410, 300, ring=col)
    for i, (a, b) in enumerate(rows):
        y = 790 + i * 160
        o += glass(80, y, 920, 136, col) + txt(130, y + 44, a, 48) + f'<div style="position:absolute;right:120px;top:{y+34}px">{pill(b, "pr" if col == RED else "pb", "font-size:28px;padding:20px 28px")}</div>'
    return o
schools = "".join(f'<svg style="position:absolute;left:{110+(i%10)*87}px;top:{720+(i//10)*84}px" width="70" viewBox="0 0 70 60"><path d="M4 26L35 6L66 26V56H4Z" fill="{BLUE if i%3 else BLUE2}"/><rect x="28" y="36" width="14" height="20" fill="#070a14"/></svg>' for i in range(50))

S = [
("01", "0:00–0:05", "HOOK: HARGA MENGUNDI", "Satu perpuluhan kosong lapan bilion ringgit. Tu harga… untuk kita semua pergi mengundi.",
 "Frame 0 = thumbnail. Kertas undi jatuh masuk peti, RM1.08 BILION mengira naik.",
 blob(BLUE, 540, 640, 500) + blob(RED, 540, 1250, 380, .35) + kick("HARGA UNTUK MENGUNDI") + ballot(290, 400, 500) +
 cen(870, "RM1.08", "font:900 190px Inter;line-height:1;letter-spacing:-6px") + cen(1070, "BILION", f"font:900 100px Inter;line-height:1;color:{BLUE2}") + src("Belanjawan 2027, peruntukan PRU16") +
 cap("<b>Tu harga…</b> untuk kita semua")),
("02", "0:05–0:11", "SEMUA GADUH SATU SOALAN", "Sejak BN keluar kerajaan, dua puluh satu Disember, orang politik gaduh satu soalan: bubar Parlimen, atau tidak?",
 "Tarikh pop. Skrin terbelah merah / biru pada ‘bubar’ dan ‘tidak’.",
 blob(RED, 250, 850, 420, .5) + blob(BLUE, 830, 850, 420, .5) + kick("SEJAK 21 DIS 2026") + cen(410, pill("BN KELUAR KERAJAAN", "pr")) +
 cen(560, "PARLIMEN", "font:900 130px Inter;line-height:1;letter-spacing:-4px") + glass(60, 760, 465, 340, RED) + glass(555, 760, 465, 340, BLUE) +
 '<div style="position:absolute;left:60px;width:465px;top:880px;text-align:center;font:900 84px Inter;line-height:1">BUBAR?</div><div style="position:absolute;left:555px;width:465px;top:880px;text-align:center;font:900 84px Inter;line-height:1">TIDAK?</div>' +
 cap("<span class='r'>bubar Parlimen,</span> atau tidak?")),
("03", "0:11–0:17", "KUMPULAN BUBAR", "UMNO nak bubar segera. Perikatan pun sama. Kata mereka, bagi rakyat pilih semula.",
 "Potret Zahid (hitam putih, cincin merah). Baris UMNO dan PN slide masuk ikut sebutan.",
 blob(RED, 540, 700, 500, .5) + kick("YANG NAK BUBAR") + side("zahid", RED, [("UMNO / BN", "BUBAR SEGERA"), ("PERIKATAN (PN)", "MANDAT BARU")]) + src("Malaysiakini, FMT · 21 Dis") +
 cap("<b>UMNO nak</b> <span class='r'>bubar segera.</span>")),
("04", "0:17–0:24", "KUMPULAN HABISKAN PENGGAL", "Anwar kata tidak. Kerajaan kekal penuh lima tahun. GPS dengan GRS pun sokong sampai habis penggal.",
 "Cermin babak 3 dalam biru, saiz dan masa yang sama supaya adil.",
 blob(BLUE, 540, 700, 500, .55) + kick("YANG TAK NAK BUBAR") + side("anwar", BLUE, [("ANWAR / PH", "PENUH 5 TAHUN"), ("GPS + GRS", "HABIS PENGGAL")]) + src("FMT, Bernama · 21–22 Dis") +
 cap("<b>Kerajaan kekal</b> <span class='k'>penuh lima tahun.</span>")),
("05", "0:24–0:31", "200 SEKOLAH", "Mahal ke pilihan raya ni? Seorang pakar ekonomi kira, duit macam tu boleh bina sampai dua ratus sekolah.",
 "Ikon sekolah pop baris demi baris (tik), 200 mengira naik. Label sumber kekal di skrin.",
 blob(BLUE, 540, 750, 500) + kick("DUIT TU BOLEH BINA…") + cen(410, "200", "font:900 200px Inter;line-height:1;letter-spacing:-6px") + cen(620, "SEKOLAH", f"font:900 60px Inter;line-height:1;color:{BLUE2}") + schools +
 cen(1170, "1 ikon = 4 sekolah", "font:700 28px Inter;color:#8a93ad") + src("Kiraan Dr Aimi Zulhazmi (UniKL), guna anggaran RM1.3b · Utusan") +
 cap("<b>boleh bina sampai</b> <span class='k'>200 sekolah.</span>")),
("06", "0:31–0:38", "TWIST: DAH ADA DALAM BAJET", "Tapi ni yang ramai tak perasan. Duit PRU16 tu… dah pun ada dalam Belanjawan 2027. Dah lulus pun.",
 "Baris bajet disapu merah, cop DAH LULUS menghentam (bunyi hit).",
 blob(RED, 540, 800, 480, .5) + kick("RAMAI TAK PERASAN") + glass(80, 420, 920, 640) + txt(130, 470, "BELANJAWAN 2027", 66) + txt(130, 560, "SURUHANJAYA PILIHAN RAYA", 32, DIM, 3) +
 f'<div style="position:absolute;left:110px;top:650px;width:860px;height:180px;border-radius:18px;background:{RED}"></div>' + txt(140, 675, "Pilihan Raya Umum Ke-16", 48) + txt(140, 745, "RM1,077,930,000", 66) +
 f'<div style="position:absolute;left:430px;top:890px;transform:rotate(-6deg);border:8px solid {BLUE2};border-radius:18px;padding:18px 30px;font:900 64px Inter;line-height:1;color:{BLUE2}">DAH LULUS</div>' + src("Anggaran Perbelanjaan Persekutuan 2027 · ilustrasi") +
 cap("<b>dah pun ada dalam</b> <span class='r'>Belanjawan 2027.</span>")),
("07", "0:38–0:46", "TERBUBAR SENDIRI", "Lagi satu. Kalau tak ada siapa bubar pun, Parlimen terbubar sendiri. Sembilan belas Disember 2027. Tak sampai setahun lagi.",
 "Garis masa dilukis dari DIS 2026 ke 19 DIS 2027, bulan menyala satu-satu, hujung bertukar merah.",
 blob(BLUE, 300, 700, 420) + blob(RED, 860, 900, 400, .5) + kick("TERBUBAR SENDIRI") + cen(420, "19 DIS", "font:900 190px Inter;line-height:1;letter-spacing:-6px") + cen(620, "2027", f"font:900 120px Inter;line-height:1;color:{RED}") +
 "".join(f'<div style="position:absolute;left:{76+i*72}px;top:{860}px;width:60px;height:120px;border-radius:14px;background:{RED if i==12 else BLUE};opacity:{1 if i==12 else .45+i*.04}"></div>' for i in range(13)) +
 txt(76, 1010, "DIS 2026", 32) + f'<div style="position:absolute;right:76px;top:1010px;font:900 32px Inter;color:{RED}">DIS 2027</div>' + cen(1100, pill("PRU PALING LEWAT FEB 2028", "pw")) +
 cap("<b>Parlimen</b> <span class='r'>terbubar sendiri.</span>")),
("08", "0:46–0:51", "SOALNYA BILA", "Maknanya, kos tu tetap kena bayar. Yang jadi soal… cuma bila.",
 "‘BAYAR?’ dipangkah, BILA? membesar dan memenuhi skrin.",
 blob(BLUE, 540, 750, 520) + kick("JADI SOALNYA…") + cen(470, "BAYAR ATAU TAK?", f"font:900 76px Inter;line-height:1;color:{DIM2};text-decoration:line-through;text-decoration-color:{RED};text-decoration-thickness:10px") +
 cen(660, "BILA?", "font:900 290px Inter;line-height:1;letter-spacing:-10px;text-shadow:0 0 90px rgba(47,107,255,.8)") + cen(1050, pill("KOS TETAP KENA BAYAR", "pb")) +
 cap("<b>Yang jadi soal…</b> <span class='k'>cuma bila.</span>")),
("09", "0:51–0:57", "ENDING: A ATAU B", "Pada kau, A, bubar sekarang? Atau B, habiskan penggal? Komen.",
 "Dua kad sama besar masuk ikut sebutan. Neutral: tiada pihak menang.",
 blob(RED, 300, 600, 440, .45) + blob(BLUE, 800, 1000, 440, .5) + kick("PADA KAU…") + glass(60, 430, 960, 300, RED) + disc(110, 525, 110, "A", RED) + txt(260, 510, "BUBAR<br>SEKARANG", 72) +
 glass(60, 780, 960, 300, BLUE) + disc(110, 875, 110, "B", BLUE) + txt(260, 860, "HABISKAN<br>PENGGAL", 72) + cen(1160, pill("A ATAU B? KOMEN ↓", "pw")) +
 cap("<b>Atau B,</b> <span class='k'>habiskan penggal?</span>")),
]
cells = "".join(f'<div class="cell"><div class="wrap"><div class="f">{b.replace(chr(60)+"div class="+chr(34)+"kick", top()+chr(60)+"div class="+chr(34)+"kick",1)}</div></div><div class="no">{n} · {t} · {ti}</div><div class="vo">“{vo}”</div><div class="fx">{fx}</div></div>' for n, t, ti, vo, fx, b in S)
open(f"{ROOT}/boards/storyboard.html", "w").write(f'''<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><h1>STORYBOARD v1: "Harga Mengundi" · style MERAH BIRU</h1>
<div class="sub">Merah = bubar sekarang. Biru = habiskan penggal. Dua-dua pihak dapat masa dan saiz yang sama. 1080×1920, lebih kurang 55 saat (masa sebenar ikut VO).</div><div class="grid">{cells}</div></body></html>''')
para = " ".join(s[3] for s in S)
rows = "\n".join(f"| {n} | {vo} | {ti}. {fx} |" for n, t, ti, vo, fx, b in S)
open(f"{ROOT}/SCRIPT.md", "w").write(f'''# Skrip VO: "Harga Mengundi" (draf 1, 23 Dis 2026, style MERAH BIRU)

Nada: neutral, macam kawan cerita. {len(para.split())} patah perkataan. Fakta dan sumber: `research/pru16-kos-2026.md`.
Fail ini dijana oleh `tools/storyboard.py`.

## Versi satu perenggan (untuk Cartesia)

{para}

## Ikut babak

| # | VO | Visual |
|---|---|---|
{rows}
''')
print(len(para.split()), "patah perkataan")
