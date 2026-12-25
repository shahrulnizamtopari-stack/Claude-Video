"""Storyboard page for mufti-video ("12 Lawan 1"), MERAH BIRU style. Frames are 405x720 (0.375 of 1080x1920).
Run: python3 make_storyboard.py && node shot.cjs"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = json.load(open(os.path.join(HERE, "../../bersatu-video/assets/geo/map.json")))
SRC = open(os.path.join(HERE, "../../sara-video/boards/storyboard.html")).read()
CSS = re.search(r"<style>(.*?)</style>", SRC, re.S).group(1) + """
.top{font:900 10.5px Inter;letter-spacing:1.5px;top:88px}.clock{font:900 10.5px Inter;top:82px;padding:4px 9px}
.kick{top:119px;font:900 10.5px Inter;letter-spacing:3px}
.cap{top:544px;font:700 18.5px Inter;color:#fff}
.note{position:absolute;left:20px;right:20px;text-align:center;font:600 10.5px Inter;line-height:1.4;color:#8a93ad}
.h{position:absolute;left:14px;right:14px;text-align:center;font:900 30px Inter;line-height:1.08;letter-spacing:-.8px}
.pill{font-size:12px;font-weight:900}.b{color:var(--blue2)}.r{color:var(--red)}
.a{position:absolute}
"""
BLUE, RED = "#2f6bff", "#e5484d"
NAMES12 = ["Kelantan","Perak","Sabah","Melaka","Kedah","Johor","Kuala Lumpur","Putrajaya","Labuan","Terengganu","Selangor","Negeri Sembilan","Pahang","Pulau Pinang"]

def man(x, y, w, col, glow=True, op=1):
    """Generic turbaned head-and-shoulders icon: stands for 'a mufti', nobody in particular."""
    g = f"filter:drop-shadow(0 0 {w/7:.0f}px {col}aa);" if glow else ""
    return (f'<svg class="a" style="left:{x}px;top:{y}px;{g}opacity:{op}" width="{w}" height="{w*1.1:.0f}" viewBox="0 0 100 110">'
            f'<path d="M8 110c0-28 17-42 42-42s42 14 42 42z" fill="{col}"/><circle cx="50" cy="42" r="21" fill="{col}"/>'
            f'<path d="M24 34c0-18 11-28 26-28s26 10 26 28c-8 5-17 7-26 7s-18-2-26-7z" fill="#fff"/>'
            f'<path d="M27 32c14-2 30-9 38-20M36 38c14-1 28-7 38-16" stroke="#b9c4e4" stroke-width="2.5" fill="none"/></svg>')

def malaysia(x, y, w, fill, view=None):
    vb = view or (0, 0, MAP["w"], MAP["h"]); sc = vb[2] / w
    p = "".join(f'<path d="{s["d"]}" fill="{fill(n)}" stroke="rgba(255,255,255,.35)" stroke-width="{.8*sc:.2f}"/>' for n, s in MAP["states"].items())
    return f'<svg class="a" style="left:{x}px;top:{y}px" width="{w}" height="{w*vb[3]/vb[2]:.0f}" viewBox="{" ".join(map(str,vb))}">{p}</svg>'

def blob(x, y, s, c, o): return f'<div class="a" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;opacity:{o};background:radial-gradient(circle,{c},transparent 68%)"></div>'
def pill(y, t, k): return f'<div class="center" style="top:{y}px"><span class="pill {k}">{t}</span></div>'
def big(x, y, w, t, c, s): return f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;text-align:center;font:900 {s}px Inter;line-height:1;letter-spacing:-3px;color:{c}">{t}</div>'

def beam(tilt):
    """Balance scale; tilt in degrees, negative = left (12) side down."""
    return f'''<svg class="a" style="left:0;top:196px;overflow:visible" width="405" height="250" viewBox="0 0 405 250">
 <path d="M202 62L166 236h72z" fill="#16224a" stroke="rgba(255,255,255,.25)"/><g transform="rotate({tilt} 202 62)">
 <rect x="52" y="57" width="300" height="9" rx="4.5" fill="#eef0ff"/><circle cx="202" cy="62" r="11" fill="#fff"/>
 <g transform="rotate({-tilt} 72 62)"><path d="M72 62L32 128M72 62L112 128" stroke="#8a93ad" stroke-width="2"/><path d="M14 128h116c-2 40-26 58-58 58s-56-18-58-58z" fill="{BLUE}"/><text x="72" y="169" text-anchor="middle" font-family="Inter" font-weight="900" font-size="42" fill="#fff" letter-spacing="-2">12</text></g>
 <g transform="rotate({-tilt} 332 62)"><path d="M332 62L292 128M332 62L372 128" stroke="#8a93ad" stroke-width="2"/><path d="M274 128h116c-2 40-26 58-58 58s-56-18-58-58z" fill="{RED}"/><text x="332" y="169" text-anchor="middle" font-family="Inter" font-weight="900" font-size="42" fill="#fff">1</text></g></g></svg>'''

S = []
def add(name, t, vo, fx, html, cap): S.append((name, t, vo, fx, html, cap))

grid12 = "".join(man(24 + (i % 4) * 46, 262 + (i // 4) * 56, 42, BLUE, False) for i in range(12))
add("HOOK", "0:00–0:05", "12 mufti sokong. Seorang mufti bantah secara terbuka. Siapa yang betul?",
    "Frame 0 dah penuh (jadi thumbnail). Nombor 12 mengira naik, ikon biru pop laju. Lepas tu satu hentakan: ikon merah muncul seorang diri. Blob biru dan merah bertembung di tengah.",
    blob(-60,170,300,BLUE,.5)+blob(190,170,300,RED,.45)+'<div class="kick">RUU MUFTI WILAYAH PERSEKUTUAN</div>'
    +big(14,150,200,"12","#fff",104)+big(214,150,177,"1",RED,104)+grid12+man(248,274,110,RED)
    +'<div class="a" style="left:209px;top:166px;width:2px;height:260px;background:linear-gradient(transparent,rgba(255,255,255,.5),transparent)"></div>'
    +'<div class="a" style="left:14px;width:200px;top:442px;text-align:center"><span class="pill pb">SOKONG</span></div><div class="a" style="left:214px;width:177px;top:442px;text-align:center"><span class="pill pr">BANTAH</span></div>',
    'Siapa yang <span class="b">betul?</span>')

lines = "".join(f'<div style="height:5px;border-radius:3px;background:#2a3863;margin-top:9px;width:{w}%"></div>' for w in (92,100,78))
add("RUU 2024", "0:05–0:12", "Tahun 2024, kerajaan bentang RUU Mufti Wilayah Persekutuan. Yang jadi panas, satu takrifan: siapa Ahli Sunnah Wal Jamaah?",
    "Kad dokumen kaca naik dari bawah dengan tilt 3D. Baris teks jadi kabur, satu baris menyala biru dan membesar: soalan takrifan.",
    blob(50,150,300,BLUE,.5)+'<div class="kick">DEWAN RAKYAT · JULAI 2024</div>'
    +f'<div class="glass" style="left:62px;top:150px;width:281px;height:296px;padding:20px;transform:perspective(900px) rotateY(-7deg) rotateX(3deg);border-color:rgba(91,140,255,.5)"><div style="font:900 10.5px Inter;letter-spacing:2px;color:#8a93ad">RANG UNDANG-UNDANG</div><div style="font:900 24px Inter;line-height:1.1;margin-top:8px">Mufti (Wilayah-<br>Wilayah Persekutuan)<br>2024</div>{lines}<div style="margin:18px -34px 0;background:{BLUE};border-radius:10px;padding:13px 10px;text-align:center;font:900 18px Inter;line-height:1.2;box-shadow:0 0 30px rgba(47,107,255,.7)">Siapa Ahli Sunnah<br>Wal Jamaah?</div></div>',
    'siapa <span class="b">Ahli Sunnah Wal Jamaah?</span>')

def tile(x, n, t): return f'<div class="glass" style="left:{x}px;top:236px;width:172px;height:142px;border-color:{BLUE};box-shadow:0 0 28px rgba(47,107,255,.4);text-align:center;padding-top:22px"><div style="display:inline-flex;width:38px;height:38px;border-radius:50%;background:{BLUE};align-items:center;justify-content:center;font:900 18px Inter">{n}</div><div style="font:900 22px Inter;margin-top:16px;letter-spacing:-.5px">{t}</div></div>'
add("DUA ALIRAN", "0:12–0:17", "Dari segi akidah, RUU ini sebut dua aliran: Asyairah dan Maturidiah.",
    "Tajuk AKIDAH dulu, garis bercabang dua, jubin 1 dan 2 pop tepat pada sebutan nama. Nota fiqah kekal di bawah supaya takrif tak nampak dipotong.",
    blob(50,170,300,BLUE,.45)+'<div class="kick">TAKRIF DALAM RUU</div>'
    +'<div class="h" style="top:148px;font-size:40px">AKIDAH</div><svg class="a" style="left:0;top:194px" width="405" height="44"><path d="M202 0V18M108 42V18H297V42" stroke="#5b8cff" stroke-width="2.5" fill="none"/></svg>'
    +tile(22,1,"Asyairah")+tile(211,2,"Maturidiah")+'<div class="note" style="top:398px">Fiqah: mazhab Syafie, dengan menghormati<br>tiga mazhab lain</div>',
    '<span class="b">Asyairah</span> dan <span class="b">Maturidiah.</span>')

row = lambda y, t: f'<div class="glass" style="left:34px;right:34px;top:{y}px;padding:12px 14px;display:flex;gap:12px;align-items:center"><span class="check" style="width:22px;height:22px;font-size:12px;flex:none">✓</span><span style="font:800 15px Inter">{t}</span></div>'
add("HUJAH PENYOKONG", "0:17–0:23", "Penyokongnya kata, ini akan memperkukuh institusi agama dan membendung fahaman ekstrem.",
    "Peta Malaysia: negeri yang muftinya menyokong menyala biru satu demi satu (bunyi tik). Dua baris ✓ masuk ikut sebutan. Perlis dan Sarawak kekal kelabu.",
    blob(40,130,320,BLUE,.4)+'<div class="kick">HUJAH PENYOKONG</div>'
    +malaysia(66,140,273,lambda n: BLUE if n in NAMES12 else "#39425e")
    +row(388,"Perkukuh institusi agama")+row(440,"Bendung fahaman ekstrem")
    +'<div class="note" style="top:500px">Biru: 12 mufti yang dilaporkan menyokong, 12 Julai 2024</div>',
    'membendung fahaman <span class="b">ekstrem.</span>')

add("DR MAZA", "0:23–0:27", "Tapi Mufti Perlis, Dr MAZA, bimbang.",
    "Potong keras ke merah. Bulatan potret (gambar sebenar, hitam putih, cincin merah) pop. Siluet ini tempat letak gambar saja.",
    blob(50,150,310,RED,.5)+'<div class="kick">SUARA YANG MEMBANTAH</div>'
    +f'<div class="a" style="left:107px;top:150px;width:190px;height:190px;border-radius:50%;overflow:hidden;background:#1d2948;box-shadow:0 0 0 5px {RED},0 0 50px rgba(229,72,77,.6)">{man(25,42,140,"#46557f",False)}</div><div class="a" style="left:107px;width:190px;top:314px;text-align:center"><span style="font:800 10.5px Inter;background:#070a14;border:1px dashed #8a93ad;color:#c9cfe2;border-radius:6px;padding:4px 8px">GAMBAR DR MAZA</span></div>'
    +'<div class="h" style="top:356px;font-size:38px">Dr MAZA</div>'+pill(410,"MUFTI PERLIS","pr"),
    'Mufti Perlis, Dr MAZA, <span class="r">bimbang.</span>')

import random; random.seed(4)
ins = "".join(f'<circle cx="{202+dx}" cy="{118+dy}" r="6" fill="#fff"/>' for dx,dy in [(-86,-22),(-60,20),(-98,16),(-48,-36),(-20,4),(18,-14),(50,24),(84,-20),(62,-42),(98,14),(4,32),(-72,48),(72,54)])
outs = "".join(f'<circle cx="{x}" cy="{y}" r="6.5" fill="#070a14" stroke="#fff" stroke-width="2.5"/>' for x,y in [(38,222),(92,240),(146,226),(256,238),(312,224),(366,238)])
add("YANG DI LUAR?", "0:27–0:34", "Macam mana dengan orang Islam yang tak ikut dua aliran ini? Adakah mereka akan dianggap sesat?",
    "Dua bulatan biru bercantum, titik (orang) masuk ke dalam. Enam titik tertinggal di luar dan berkelip. Tanda soal besar pop, kamera zoom ke luar bulatan.",
    blob(50,130,300,BLUE,.35)+blob(60,330,280,RED,.4)+'<div class="kick">KEBIMBANGAN DR MAZA</div>'
    +f'<svg class="a" style="left:0;top:146px" width="405" height="260"><circle cx="138" cy="118" r="88" fill="rgba(47,107,255,.32)" stroke="#5b8cff" stroke-width="3"/><circle cx="267" cy="118" r="88" fill="rgba(47,107,255,.32)" stroke="#5b8cff" stroke-width="3"/>{ins}{outs}</svg>'
    +'<div class="a" style="left:50px;width:176px;top:152px;text-align:center;font:900 11px Inter;letter-spacing:1px">ASYAIRAH</div><div class="a" style="left:179px;width:176px;top:152px;text-align:center;font:900 11px Inter;letter-spacing:1px">MATURIDIAH</div>'
    +'<div class="h" style="top:412px;font-size:38px">Yang di luar?</div>'+pill(468,"DIANGGAP SESAT?","pg"),
    'Adakah mereka dianggap <span class="r">sesat?</span>')

add("TITAH RAJA PERLIS", "0:34–0:40", "Kemudian, Raja Perlis pula bertitah: baginda tidak berkenan nama Majlis Raja-Raja digunakan untuk menyokong RUU ini.",
    "Bunyi jadi senyap, gerak perlahan dan hormat. Tiada gambar baginda. Pill “12 LAWAN 1” hilang sekejap. Kad titah naik, frasa ‘tidak berkenan’ disapu putih.",
    blob(50,140,310,BLUE,.45)+'<div class="kick">TITAH · JULAI 2024</div>'
    +'<div class="h" style="top:146px;font-size:34px">Raja Perlis</div>'
    +f'<div class="glass" style="left:30px;right:30px;top:204px;padding:20px 22px 18px;border-color:rgba(255,255,255,.28)"><div style="font:900 11px Inter;letter-spacing:2px;color:#8a93ad;margin-bottom:12px">RINGKASAN TITAH</div><div style="font:800 20px Inter;line-height:1.42">Baginda <span style="background:#fff;color:#0a0f1f;padding:1px 6px;border-radius:5px">tidak berkenan</span> nama Majlis Raja-Raja digunakan dalam usaha menyokong RUU ini.</div><div style="font:700 10.5px Inter;color:#8a93ad;margin-top:16px">Sumber: Sinar Harian, Julai 2024</div></div>',
    'baginda <b>tidak berkenan</b>')

add("RAMAI = BETUL?", "0:40–0:44", "Kalau ramai itu tanda betul, kenapa masih ada yang membantah?",
    "Neraca jatuh ke sebelah 12 dengan bunyi berat. Pada ‘membantah’, pinggan merah bergegar.",
    blob(-60,200,320,BLUE,.55)+'<div class="kick">FIKIR SEKEJAP</div><div class="h" style="top:148px;font-size:36px">Ramai = <span class="b">betul?</span></div>'+beam(-11),
    'kenapa masih ada yang <span class="r">membantah?</span>')
add("SEORANG = BETUL?", "0:44–0:47", "Kalau seorang itu yang betul, kenapa 12 lagi tak setuju?",
    "Neraca yang sama terbalik ke sebelah 1. Dua babak ini simetri, jadi video tak menyebelahi sesiapa.",
    blob(160,200,320,RED,.55)+'<div class="kick">FIKIR SEKALI LAGI</div><div class="h" style="top:148px;font-size:36px">Seorang = <span class="r">betul?</span></div>'+beam(11),
    'kenapa 12 lagi <span class="b">tak setuju?</span>')

card = lambda x, n, t, c: f'<div class="a" style="left:{x}px;top:204px;width:172px;height:196px;border-radius:16px;background:{c};box-shadow:0 0 44px {c}99;text-align:center;padding-top:26px"><div style="font:900 100px Inter;line-height:1;letter-spacing:-4px">{n}</div><div style="font:900 13px Inter;letter-spacing:1px;margin-top:18px">{t}</div></div>'
add("ENDING", "0:47–0:50", "Anda dengan yang 12, atau yang seorang?",
    "Neraca seimbang jadi dua kad. Kad berdenyut bergilir: 12 pada ‘12’, 1 pada ‘seorang’. Frame akhir sambung balik ke frame 0 untuk loop.",
    blob(-60,170,300,BLUE,.5)+blob(190,170,300,RED,.45)+'<div class="kick">GILIRAN ANDA</div><div class="h" style="top:148px;font-size:34px">Anda dengan siapa?</div>'
    +card(22,"12","SOKONG",BLUE)+card(211,"1","BANTAH",RED)+pill(432,'<span style="font-size:17px">12 ATAU 1? KOMEN ↓</span>',"pg"),
    'Anda dengan <span class="b">12</span>, atau <span class="r">seorang?</span>')

TOP = '<div class="top"><i></i>RUU MUFTI · ISU SEMASA</div><div class="clock">● 12 LAWAN 1</div>'
cells = "".join(f'<div class="cell"><div class="f">{h}{TOP if i != 7 else TOP.split("</div>")[0] + "</div>"}<div class="cap">{c}</div></div><div class="no">{i:02d} · {t} · {n}</div><div class="vo">“{v}”</div><div class="fx">{x}</div></div>' for i,(n,t,v,x,h,c) in enumerate(S,1))
open(os.path.join(HERE,"storyboard.html"),"w").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><h1>STORYBOARD: “12 Lawan 1” · RUU Mufti Wilayah Persekutuan · style MERAH BIRU</h1><div class="sub">1080×1920 · lebih kurang 50 saat · <b style="color:#5b8cff">biru = 12 yang sokong</b>, <b style="color:#e5484d">merah = seorang yang bantah</b>, macam dua penjuru gelanggang. Pill “12 LAWAN 1” kekal sepanjang video (kecuali babak titah). Masa akan ikut voiceover sebenar.</div><div class="grid">{cells}</div></body></html>')
