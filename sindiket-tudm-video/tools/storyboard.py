import json,math,re,pathlib
R=pathlib.Path(__file__).resolve().parent.parent
css=re.search(r'(?s)<style>(.*?)</style>',(R/'../siasatan-video/boards/storyboard.html').read_text()).group(1)
geo=json.loads((R/'../bersatu-video/assets/geo/my-states.json').read_text())
K=47; P=lambda lo,la:((lo-99.3)*K+60,(7.8-la)*K*1.0+30)
def rings(g):
    return [g['coordinates'][0]] if g['type']=='Polygon' else [p[0] for p in g['coordinates']]
paths=''
for f in geo['features']:
    nm=str(f['properties'])
    d=''
    for r in rings(f['geometry']):
        d+='M'+'L'.join('%.1f,%.1f'%P(*c[:2]) for c in r)+'Z'
    hot='Sabah' in nm or 'Labuan' in nm
    paths+=f'<path d="{d}" fill="{"#3a1620" if hot else "#16224a"}" stroke="{"#e5484d" if hot else "rgba(255,255,255,.18)"}" stroke-width="1.5"/>'
sub,lab,taw=P(101.55,3.13),P(115.25,5.30),P(118.12,4.31)
def arc(a,b,h): return f'<path d="M{a[0]},{a[1]}Q{(a[0]+b[0])/2},{min(a[1],b[1])-h} {b[0]},{b[1]}" fill="none" stroke="#e5484d" stroke-width="6" stroke-dasharray="16 12" stroke-linecap="round"/>'
def dot(p,c): return f'<circle cx="{p[0]}" cy="{p[1]}" r="26" fill="none" stroke="{c}" stroke-width="3" opacity=".6"/><circle cx="{p[0]}" cy="{p[1]}" r="11" fill="#fff" stroke="{c}" stroke-width="6"/>'
mapsvg=f'<svg style="position:absolute;left:0;top:560px" width="1080" height="420" viewBox="0 0 1080 420">{paths}{arc(sub,lab,190)}{arc(sub,taw,300)}{dot(sub,"#2f6bff")}{dot(lab,"#e5484d")}{dot(taw,"#e5484d")}</svg>'
por=lambda x,y,s,c='var(--blue)':f'<div class="por" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;border:8px solid {c};box-shadow:0 0 70px rgba(47,107,255,.5)"><img src="../assets/photos/khaled-cut.png" style="object-position:50% 0;transform:scale(1.02)"></div>'
c=lambda y,h,st='':f'<div class="c" style="top:{y}px;{st}">{h}</div>'
pill=lambda k,t,s=30:f'<span class="pill {k}" style="font-size:{s}px">{t}</span>'
glass=lambda x,y,w,h,inner,b='':f'<div class="glass" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{b}">{inner}</div>'
person=lambda col:f'<svg width="76" height="92" viewBox="0 0 76 92"><circle cx="38" cy="22" r="19" fill="{col}"/><path d="M4 92V74a28 28 0 0 1 28-28h12a28 28 0 0 1 28 28v18z" fill="{col}"/></svg>'
people=''.join(person('#e5484d' if i<9 else '#2a3558') for i in range(29))
plane=lambda col,w:f'<svg width="{w}" height="{w}" viewBox="0 0 24 24" fill="{col}"><path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.500V19l-2 1.500V22l3.500-1 3.500 1v-1.500L13 19v-5.500z"/></svg>'
row=lambda y,ic,t,k,p,b='':glass(90,y,900,170,f'<div style="position:absolute;left:36px;top:41px">{ic}</div><div style="position:absolute;left:150px;top:0;height:166px;display:flex;align-items:center;font:900 40px/1.2 Inter"><span>{t}</span></div><div style="position:absolute;right:32px;top:52px">{pill(k,p,26)}</div>',b)
ab=lambda y,l,col,t:glass(60,y,960,260,f'<div style="position:absolute;left:44px;top:75px;width:110px;height:110px;border-radius:50%;background:{col};border:5px solid #fff;font:900 56px Inter;line-height:100px;text-align:center">{l}</div><div style="position:absolute;left:200px;right:30px;top:68px;font:900 54px Inter;line-height:62px">{t}</div>',f'border-color:{col};')
ticks=''.join(f'<i style="display:inline-block;width:32px;height:88px;border-radius:9px;margin:0 5px;background:var(--red)"></i>' for _ in range(21))
S=[
('HOOK',6,'HARI TERAKHIR SEBAGAI MENTERI','b',.5,.35,
 por(300,400,480)+c(930,'<span style="font:900 100px Inter;letter-spacing:-3px;line-height:1;text-decoration:line-through;text-decoration-color:var(--red);text-decoration-thickness:12px">“SINDIKET TUDM”</span>')+c(1080,pill('pr','JANGAN PANGGIL MACAM TU',34)),
 '<b>Jangan panggil <span class="r">sindiket TUDM.</span></b>',
 'Jangan panggil sindiket TUDM. Itu antara permintaan terakhir Khaled Nordin, di hari terakhir dia sebagai Menteri Pertahanan.',
 'Frame 0 = thumbnail (tiada fade). Potret cincin biru. Garis merah potong “SINDIKET TUDM” pada sebutan (bunyi hit), pill merah pop.'),
('ANGKA BESAR',7,'DIPERCAYAI DISELUDUP','r',.25,.55,
 c(470,'<span class="big" style="color:var(--red);font-size:250px">3 TAN</span>')+c(740,'<span style="font:900 40px Inter;letter-spacing:8px;color:var(--dim)">SYABU</span>')+glass(140,850,800,200,'<div class="c" style="top:48px;font:900 100px Inter;line-height:1;letter-spacing:-3px">RM156 JUTA</div>'),
 '<b><span class="r">RM156 juta.</span></b>',
 'Kenapa nama tu melekat? Sebab kes ni besar. Dipercayai tiga tan syabu, seratus lima puluh enam juta ringgit.',
 'Nombor mengira 0 → 3 TAN (tik), kemudian kad kaca naik dan RM mengira ke 156 JUTA (ching). Blob merah masuk.'),
('DUA PANGKALAN',7,'SEJAK OGOS 2024','r',.35,.4,
 mapsvg+c(400,'<span class="big" style="font-size:150px;letter-spacing:-4px">21 <span style="font-size:70px;letter-spacing:0">KALI</span></span>')
 +f'<div style="position:absolute;left:{sub[0]-70}px;top:{560+sub[1]+120}px;font:900 28px Inter;color:var(--blue2);letter-spacing:2px">LEMBAH KLANG</div>'
 +f'<div style="position:absolute;right:{1080-lab[0]+38}px;top:{560+lab[1]-10}px;font:900 28px Inter;letter-spacing:2px">LABUAN</div>'
 +f'<div style="position:absolute;right:44px;top:{560+taw[1]+44}px;font:900 28px Inter;letter-spacing:2px">TAWAU</div>'
 +c(1060,ticks),
 '<b>Dua puluh satu <span class="r">kali.</span></b>',
 'Menteri Dalam Negeri kata, ia melalui dua pangkalan TUDM: Labuan dan Tawau. Dua puluh satu kali.',
 'Garis putus merah terbang dari Lembah Klang ke Labuan, lepas tu Tawau; pin pop ikut sebutan. 21 bar kecil menyala satu-satu (tik).'),
('9 DARIPADA 29',4,'DITAHAN SETAKAT 22 DIS','r',.3,.35,
 c(400,'<span class="big" style="color:var(--red)">9</span><span style="font:900 70px Inter;color:var(--dim)"> / 29</span>')+f'<div style="position:absolute;left:120px;width:840px;top:640px;display:flex;flex-wrap:wrap;justify-content:center;gap:22px 28px">{people}</div>'+c(1140,pill('pr','9 PEGAWAI & ANGGOTA TUDM')),
 '<b><span class="r">Sembilan,</span> warga TUDM.</b>',
 'Dua puluh sembilan orang ditahan. Sembilan, warga TUDM.',
 '29 ikon orang muncul berderet; 9 bertukar merah pada “sembilan”. Tiada muka, tiada nama suspek.'),
('HUJAH KHALED',4,'HUJAH KHALED NORDIN','b',.6,.1,
 por(420,390,240)+glass(80,690,920,380,'<div style="position:absolute;left:44px;top:18px;font:900 150px/1 Inter;color:var(--blue)">“</div><div class="c" style="top:128px;left:40px;right:40px;font:900 58px Inter;line-height:72px">Bukan TUDM yang dalangi… <span style="color:var(--blue2)">hanya segelintir</span></div>')+c(1110,'<span style="font:900 28px Inter;letter-spacing:5px;color:var(--dim)">SIDANG MEDIA · 23 DIS 2026</span>'),
 '<b>Bukan TUDM yang <span class="k">dalangi.</span></b>',
 'Tapi kata Khaled, bukan TUDM yang dalangi. Hanya segelintir.',
 'Kad petikan kaca naik, perkataan muncul ikut VO, “hanya segelintir” disapu biru. Petikan terus dari Utusan.'),
('BANDING MAS',6,'CONTOH YANG DIA BAGI','b',.45,.25,
 row(440,plane('#5b8cff',88),'Juruterbang MAS<br>ditahan','pb','JULAI')+row(650,'<span style="font:900 80px/88px Inter;color:var(--dim)">?</span>','“Sindiket MAS”','pw','TAK ADA')
 +row(860,plane('#e5484d',88),'Anggota TUDM<br>ditahan','pr','NOV')+row(1070,'<span style="font:900 80px/88px Inter;color:var(--red)">!</span>','“Sindiket TUDM”','pr','MELEKAT','border-color:var(--red);'),
 '<b>tak ada orang sebut <span class="k">sindiket MAS.</span></b>',
 'Dia banding: juruterbang MAS pun ditahan kes dadah, tapi tak ada orang sebut sindiket MAS.',
 'Empat baris kaca slide dari kiri satu-satu. Pill “TAK ADA” putih, “MELEKAT” merah hentak. Tiada logo syarikat atau tentera.'),
('NAMA CADANGAN',5,'ISTILAH YANG DIA MINTA','b',.6,.15,
 glass(120,430,840,170,'<div class="c" style="top:52px;font:900 60px Inter;line-height:1;color:var(--dim2);text-decoration:line-through;text-decoration-color:var(--red);text-decoration-thickness:8px">SINDIKET TUDM</div>')+c(630,'<span style="font:900 80px/1 Inter;color:var(--blue2)">↓</span>')
 +glass(80,750,920,330,'<div class="c" style="top:54px;font:900 76px Inter;line-height:1;color:#fff">SINDIKET DADAH</div><div class="c" style="top:158px;left:50px;right:50px;font:700 42px Inter;line-height:56px;color:#c9d6ff">membabitkan anggota TUDM<br>yang salah guna aset</div>','border-color:var(--blue);box-shadow:0 0 70px rgba(47,107,255,.35);'),
 '<b>anggota TUDM <span class="k">salah guna aset.</span></b>',
 'Dia minta sebut: sindiket dadah, yang babitkan anggota TUDM salah guna aset.',
 'Label lama dipotong dan pudar, label baru menaip masuk dalam kad sempadan biru (ding).'),
('SOALAN BESAR',8,'YANG BELUM TERJAWAB','r',.2,.6,
 row(420,'<span style="font:900 80px/88px Inter;color:var(--red)">1</span>','Macam mana<br>boleh lepas?','pr','21 KALI')+row(630,'<span style="font:900 80px/88px Inter;color:var(--red)">2</span>','Ketua sindiket<br>yang disyaki','pr','DIBURU')
 +c(850,'<span class="big" style="font-size:280px;color:var(--red)">?</span>'),
 '<b>macam mana <span class="r">boleh lepas?</span></b>',
 'Tapi soalan besar belum terjawab. Dua puluh satu kali, macam mana boleh lepas? Dan ketua sindiket yang disyaki, masih diburu.',
 'Pill atas bertukar merah “KES MASIH JALAN”. Dua baris masuk ikut soalan, tanda ? besar berdenyut perlahan.'),
('ENDING: PILIH',6,'PADA KAU?','b',.45,.45,
 ab(420,'A','var(--blue)','NAMA TU<br>TAK ADIL')+ab(720,'B','var(--red)','NAMA BUKAN<br>ISU UTAMA')+c(1050,pill('pw','A ATAU B? KOMEN ↓',36))+c(1180,'<span style="font:700 28px Inter;color:var(--dim)">Suspek tak bersalah sehingga dibuktikan di mahkamah</span>'),
 '<b><span class="k">A</span> atau <span class="r">B?</span> Komen.</b>',
 'Pada kau? A, nama tu tak adil. B, nama bukan isu utama. Komen.',
 'Kad A biru dan B merah masuk ikut sebutan. Nota praduga tak bersalah kekal di bawah sampai habis.'),
]
cells='';t=0;words=0;md=''
for i,(n,d,k,mood,bo,ro,body,cap,vo,fx) in enumerate(S,1):
    red=i>=8
    clock=('KES MASIH JALAN','rgba(229,72,77,.25)','#e5484d') if red else ('HARI TERAKHIR','rgba(47,107,255,.22)','#2f6bff')
    ts=lambda s:f'{s//60}:{s%60:02d}'
    cells+=f'''<div class="cell"><div class="wrap"><div class="f"><div class="blob" style="left:20px;top:120px;width:1040px;height:1040px;background:radial-gradient(circle,#2f6bff 0,transparent 68%);opacity:{bo*.7}"></div><div class="blob" style="left:160px;top:640px;width:760px;height:760px;background:radial-gradient(circle,#e5484d 0,transparent 68%);opacity:{ro*.7}"></div><div class="top"><i></i>MALAYSIA 2026 · ISU SEMASA</div><div class="clock" style="background:{clock[1]};border:2px solid {clock[2]};letter-spacing:2px;font-size:24px">● {clock[0]}</div><div class="kick">{k}</div>{body}<div class="cap">{cap}</div></div></div><div class="no">{i:02d} · {ts(t)}–{ts(t+d)} · {n}</div><div class="vo">“{vo}”</div><div class="fx">{fx}</div></div>'''
    t+=d;words+=len(vo.split());md+=f'| {i:02d} | {n} | {vo} | {fx} |\n'
html=f'''<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body><h1>STORYBOARD v1: "Jangan Panggil Sindiket TUDM" · style MERAH BIRU</h1><div class="sub">1080×1920 · ±{t} s (masa sebenar ikut VO) · {words} patah perkataan · sambungan video “96 Kilo di Pangkalan Tentera”.<br><span style="color:#5b8cff">Biru = hujah Khaled</span>, <span style="color:#e5484d">merah = kes dadah / soalan</span> · tiada nama atau muka suspek · dua belah pihak diberi ruang, penonton pilih di hujung.</div><div class="grid">{cells}</div></body></html>'''
(R/'boards/storyboard.html').write_text(html)
(R/'SCRIPT.md').write_text(f'''# Skrip VO: "Jangan Panggil Sindiket TUDM" (draf 1, 23 Dis 2026)

Style MERAH BIRU. {words} patah perkataan, anggaran {t} s. Status: **final dirender** (51.4 s). VO yang dirakam habis di "masih diburu"; soalan A/B jadi kad penutup senyap ±4 s.

| # | Babak | VO | Visual |
|---|---|---|---|
{md}
## Versi untuk rakam VO

{" ".join(s[8] for s in S)}

## Nota
- Fakta dan sumber: `research/sindiket-tudm-label-2026.md`.
- "Hari terakhir" merujuk 23 Dis (jawatan dilepaskan 24 Dis). Angka tahanan setakat 22 Dis: semak semula sebelum upload.
- Gambar `khaled-cut.png` dibekalkan pengguna (sama macam video UMNO keluar).
- Skrip dan papan dijana oleh `tools/storyboard.py`.
''')
print(t,words)
