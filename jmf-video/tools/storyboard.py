"""Storyboard "23 Minit" (MERAH BIRU). python3 tools/gen.py -> boards/storyboard.html, then
node boards/shot.cjs boards/storyboard.html boards/storyboard.png 1.4   (also writes SCRIPT.md)"""
import os,re
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=open(f"{ROOT}/../ecrl-video/tools/storyboard.py").read()
CSS=re.search(r'CSS = r"""(.*?)"""',src,re.S).group(1).replace("width:2245px","width:2670px").replace("repeat(5,405px)","repeat(6,405px)")
B,B2,R,W,D="#2f6bff","#5b8cff","#e5484d","#eef0ff","#8a93ad"
F=[]
def blob(c,x,y,r,a=.5): return f'<div class="blob" style="left:{x-r}px;top:{y-r}px;width:{2*r}px;height:{2*r}px;background:radial-gradient(circle,{c} 0,transparent 68%);opacity:{a}"></div>'
def top(red=False):
    s="background:rgba(229,72,77,.18);border:2px solid rgba(229,72,77,.7)" if red else "background:rgba(47,107,255,.16);border:2px solid rgba(91,140,255,.6)"
    return f'<div class="top"><i></i>YONG PENG-SEGAMAT</div><div class="clock" style="{s}">{"● 4 MAUT" if red else "● 11.37 MALAM"}</div>'
def kick(t): return f'<div class="kick">{t}</div>'
def pill(t,c="pw",y=None,e=""):
    p=f'<span class="pill {c}" style="{e}">{t}</span>'
    return p if y is None else f'<div class="c" style="top:{y}px">{p}</div>'
def txt(t,y,s,c=W,e=""): return f'<div class="c" style="top:{y}px;font:900 {s}px Inter;line-height:1.04;letter-spacing:-2px;color:{c};{e}">{t}</div>'
def glass(x,y,w,h,inner="",e=""): return f'<div class="glass" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{e}">{inner}</div>'
def svg(b,y=380,h=760): return f'<svg style="position:absolute;left:0;top:{y}px" width="1080" height="{h}" viewBox="0 0 1080 {h}">{b}</svg>'
def car(x,y,c,rot=0,w=120,h=220):
    return (f'<g transform="translate({x} {y}) rotate({rot})"><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="34" fill="{c}"/>'
     f'<rect x="{-w/2+16}" y="{-h/2+52}" width="{w-32}" height="36" rx="10" fill="#070a14"/><rect x="{-w/2+20}" y="{h/2-50}" width="{w-40}" height="24" rx="8" fill="#070a14"/>'
     f'<path d="M{-w/2+18} {-h/2+6}h22M{w/2-40} {-h/2+6}h22" stroke="#fff" stroke-width="9" stroke-linecap="round"/></g>')
def lorry(x,y): return f'<g transform="translate({x} {y})"><rect x="-75" y="-190" width="150" height="90" rx="18" fill="#c9cfe6"/><rect x="-60" y="-172" width="120" height="28" rx="8" fill="#070a14"/><rect x="-82" y="-90" width="164" height="290" rx="10" fill="#8a93ad"/></g>'
def road(h=760): return f'<rect x="230" y="0" width="620" height="{h}" fill="#0c1226"/><path d="M240 0V{h}M840 0V{h}" stroke="rgba(255,255,255,.35)" stroke-width="6"/><path d="M528 0V{h}M552 0V{h}" stroke="#fff" stroke-width="9"/>'
def fr(t,title,vo,fx,body,cap,red=False): F.append((t,title,vo,fx,top(red)+body+f'<div class="cap">{cap}</div>'))

fr("0:00–0:05","HOOK","Dua puluh tiga minit. Itu je yang tinggal sebelum tahun baru.",
 "Frame 0 = thumbnail. Jam 11:37 terus nampak, ‘23 MINIT’ hentak merah. Bunyi: detik jam sahaja.",
 blob(B,540,600,480)+blob(R,540,1150,420,.4)+kick("31 DISEMBER 2026")+'<div class="c big" style="top:430px;font-size:270px">11:37</div>'+txt("23 MINIT",800,170,R)+pill("SEBELUM TAHUN BARU","pr",1020),
 "<b>Itu je yang tinggal</b> sebelum")
fr("0:05–0:12","DUA BERADIK","Tapi dua beradik ni tak sempat pun tengok 2027. Seorang empat tahun. Seorang lagi baru setahun.",
 "‘2027’ garis luar sahaja, menyala separuh lalu padam. Kad 4 dan 1 masuk ikut sebutan. Tiada nama, tiada gambar budak.",
 blob(B,540,820,460)+kick("DUA BERADIK")+txt("2027",430,250,"transparent","-webkit-text-stroke:4px rgba(255,255,255,.28)")
 +"".join(glass(x,780,w,w,f'<div style="text-align:center;padding-top:{p}px;font:900 {s}px Inter;line-height:1">{n}<div style="font-size:32px;letter-spacing:6px;color:{D};margin-top:14px">TAHUN</div></div>') for x,w,p,s,n in((120,440,80,210,4),(620,340,70,150,1))),
 "<b>Seorang lagi</b> <span class='k'>baru setahun.</span>")
fr("0:12–0:19","AYAH MEREKA","Malam 31 Disember, Jalan Yong Peng-Segamat. Ayah mereka, Leftenan Mohamad Farid, pegawai JMF, 34 tahun.",
 "Kad nama kaca naik perlahan. Siluet umum, tiada lencana JMF sebenar. Boleh tukar gambar kalau ada izin.",
 blob(B,540,700,500)+kick("AYAH MEREKA")+glass(100,420,880,660)
 +f'<svg style="position:absolute;left:400px;top:470px" width="280" height="280" viewBox="0 0 100 100"><circle cx="50" cy="50" r="47" fill="#1d2948" stroke="{B}" stroke-width="3"/><circle cx="50" cy="40" r="16" fill="#5b6582"/><path d="M21 82c4-20 16-25 29-25s25 5 29 25a47 47 0 0 1-58 0" fill="#5b6582"/></svg>'
 +txt("LEFTENAN",785,38,B2,"letter-spacing:8px")+txt("MOHAMAD FARID",845,88)+pill("PEGAWAI JMF · 34 TAHUN","pb",970),
 "<b>Leftenan</b> <span class='k'>Mohamad Farid,</span>")
fr("0:19–0:26","RAJAH: DIA POTONG","Mereka sekeluarga ada di lorong sendiri. Dari arah depan, sebuah SUV dipercayai cuba memotong lori.",
 "Rajah dari atas. Kereta biru turun di lorongnya. SUV merah keluar dari belakang lori, ekor merah dilukis. Label ‘RAJAH ILUSTRASI’ kekal.",
 blob(R,690,950,380,.4)+kick("SIASATAN AWAL POLIS")+svg(road()+lorry(385,420)+car(695,160,B,180)+f'<path d="M385 740C400 690 660 740 690 650" stroke="{R}" stroke-width="12" stroke-dasharray="22 16" fill="none"/>'+car(695,570,R)+f'<path d="M695 300V420" stroke="#fff" stroke-width="8" stroke-dasharray="18 14"/>')
 +f'<div style="position:absolute;left:875px;top:520px;font:900 30px Inter;color:{B2};line-height:1.2">KELUARGA<br>FARID</div><div style="position:absolute;left:875px;top:935px;font:900 34px Inter;color:{R}">SUV</div><div style="position:absolute;left:95px;top:790px;font:900 34px Inter;color:{D}">LORI</div>'+pill("RAJAH ILUSTRASI","pw",1180,"font-size:28px;padding:14px 28px"),
 "<b>SUV</b> <span class='r'>dipercayai cuba memotong</span>")
fr("0:26–0:34","GARISAN BERKEMBAR","Di garisan berkembar! Garisan yang budak sekolah memandu pun tahu, JANGAN POTONG. Dia tak sempat masuk balik.",
 "Zoom punch ke garisan. Dua garis putih dilukis atas ke bawah, hentakan pada ‘JANGAN POTONG’. Skrin terus hitam 0.4 s: tiada babak langgar.",
 blob(R,540,760,520,.6)+kick("GARISAN BERKEMBAR")+svg('<path d="M490 0V760M590 0V760" stroke="#fff" stroke-width="46"/>')
 +f'<div class="c" style="top:640px"><div style="display:inline-block;background:{R};padding:34px 60px;border-radius:28px;transform:rotate(-4deg);font:900 118px Inter;line-height:1;letter-spacing:-3px;box-shadow:0 0 90px rgba(229,72,77,.6)">JANGAN<br>POTONG</div></div>',
 "<b>pun tahu,</b> <span class='r'>JANGAN POTONG.</span>",True)
rows=[("AYAH","34 TAHUN","MAUT"),("ABANG","4 TAHUN","MAUT"),("ADIK","1 TAHUN","MAUT"),("IBU","DI HOSPITAL","PARAH")]
fr("0:34–0:44","SATU MALAM","Dan yang kena, keluarga yang tak bersalah. Ayah, maut. Abang, maut. Adik, maut. Si ibu parah di hospital. Satu malam, dia hilang suami dan dua anak.",
 "Empat baris. Setiap ‘maut’ padamkan satu baris dengan dentum rendah. Baris IBU sahaja tinggal terang, keseorangan.",
 blob(R,540,750,500,.45)+kick("SATU MALAM")+"".join(glass(80,410+i*185,920,160,f'<div style="position:absolute;left:44px;top:32px;font:900 56px Inter;line-height:1;opacity:{1 if i==3 else .5}">{a}<div style="font-size:28px;letter-spacing:4px;color:{D};margin-top:12px">{b}</div></div><span class="pill {"pw" if i==3 else "pr"}" style="position:absolute;right:40px;top:44px">{c}</span>') for i,(a,b,c) in enumerate(rows)),
 "<b>hilang</b> <span class='r'>suami dan dua anak.</span>",True)
fr("0:44–0:50","HASRAT TERAKHIR","Bulan lepas, Farid kata nak pergi memancing. Hasrat tu takkan jadi sampai bila-bila.",
 "Joran dan tali dilukis garis putih, pelampung terapung atas riak biru. Pada ‘takkan jadi’, riak berhenti dan warna pudar. Hampir senyap.",
 blob(B,540,950,480)+kick("HASRAT TERAKHIR")+svg(f'<path d="M130 640L700 110" stroke="#eef0ff" stroke-width="12" stroke-linecap="round"/><path d="M700 110C760 250 770 360 770 500" stroke="rgba(255,255,255,.6)" stroke-width="4" fill="none"/><circle cx="770" cy="515" r="26" fill="{R}"/><path d="M744 515a26 26 0 0 1 52 0" fill="#fff"/>'+"".join(f'<ellipse cx="770" cy="545" rx="{r}" ry="{r*.22}" fill="none" stroke="{B2}" stroke-width="5" opacity="{o}"/>' for r,o in((70,.9),(140,.55),(220,.3))))+txt("“NAK PERGI<br>MEMANCING”",1010,80),
 "<b>Farid kata</b> <span class='k'>nak pergi memancing.</span>",True)
fr("0:50–0:55","SATU LIANG","Esoknya, tiga beranak dikebumikan dalam satu liang. Satu liang!",
 "Tiga cahaya putih turun dan bergabung jadi satu. Nombor ‘3’ mengecil jadi ‘1’. Tiada gambar kubur atau jenazah.",
 blob(B,540,700,420,.3)+kick("JUMAAT · 1 JANUARI 2027")+svg("".join(f'<path d="M{x} 40C{x} 190 540 170 540 330" stroke="rgba(255,255,255,.5)" stroke-width="5" fill="none"/><circle cx="{x}" cy="40" r="{r}" fill="#fff"/>' for x,r in((300,30),(540,22),(780,16))),420,360)+txt("1",760,300)+txt("LIANG LAHAD",1060,66,W,"letter-spacing:4px"),
 "<b>dikebumikan dalam</b> <b>satu liang.</b>",True)
fr("0:55–1:03","UNTUK APA?","Untuk apa? Untuk jimat beberapa minit di belakang lori? Pemandu SUV tu pun maut. Dia takkan dapat betulkan apa-apa lagi.",
 "Dua kad berlawan: BEBERAPA MINIT (kecil) dan 4 NYAWA (gergasi merah). Tiada nama atau kaum pemandu SUV.",
 blob(R,540,980,500,.55)+kick("UNTUK APA?")+glass(190,420,700,210)+txt("BEBERAPA<br>MINIT",452,68,D)+txt("↓",650,80,D)+txt("4",745,330,R,"text-shadow:0 0 90px rgba(229,72,77,.6)")+txt("NYAWA",1085,90),
 "<b>Untuk jimat</b> <span class='r'>beberapa minit</span>",True)
fr("1:03–1:11","“SEMPAT JE NI”","Tapi kau yang tengah dengar ni, masih boleh. Kau yang suka himpit, suka potong di garisan berkembar, yang rasa “sempat je ni”.",
 "Pandangan pemandu: belakang lori besar di depan. Buih fikiran ‘sempat je ni…’ ditaip, lampu depan datang dari kanan.",
 blob(R,850,760,300,.5)+kick("KAU?")+svg('<path d="M0 760L430 330H650L1080 760Z" fill="#0c1226"/><path d="M540 340L575 760M552 340L625 760" stroke="#fff" stroke-width="8"/><rect x="190" y="170" width="330" height="400" rx="14" fill="#8a93ad"/><path d="M355 180V540" stroke="#5b6582" stroke-width="6"/><rect x="205" y="525" width="60" height="26" fill="#e5484d"/><rect x="445" y="525" width="60" height="26" fill="#e5484d"/><circle cx="690" cy="395" r="26" fill="#fff"/><circle cx="765" cy="395" r="26" fill="#fff"/><circle cx="690" cy="395" r="60" fill="#fff" opacity=".18"/><circle cx="765" cy="395" r="60" fill="#fff" opacity=".18"/>')
 +f'<div style="position:absolute;left:480px;top:420px;background:#fff;color:#0a0f1f;font:900 52px Inter;line-height:1;padding:32px 42px;border-radius:44px 44px 44px 8px">sempat je ni…</div>',
 "<b>yang rasa</b> <span class='r'>“sempat je ni”.</span>",True)
fr("1:11–1:17","BUKAN NYAWA KAU SEORANG","Yang kau pertaruhkan tu bukan nyawa kau seorang. Itu anak orang. Itu suami orang.",
 "Teks besar sahaja, satu hentakan setiap ayat. Ini kemuncak marah video.",
 blob(R,540,780,540,.6)+kick("YANG KAU PERTARUHKAN")+txt("ITU ANAK<br>ORANG.",450,150)+txt("ITU SUAMI<br>ORANG.",840,150,R),
 "<b>Itu</b> <span class='r'>suami orang.</span>",True)
fr("1:17–1:25","ENDING: SABAR","Lori depan lambat? Sabar. Al-Fatihah buat Farid dan dua anaknya. Tag kawan kau yang suka potong ikut suka hati.",
 "Merah surut, biru balik. ‘SABAR.’ menetap, kemudian kad Al-Fatihah, akhir sekali pill TAG.",
 blob(B,540,700,540,.6)+kick("LORI DEPAN LAMBAT?")+txt("SABAR.",440,230)+glass(110,770,860,240)+txt("AL-FATIHAH",810,82)+txt("Takziah kepada semua keluarga mangsa",925,34,D,"letter-spacing:0;font-weight:700")+pill("TAG KAWAN YANG SUKA POTONG ↓","pb",1110),
 "<b>Lori depan lambat?</b> <span class='k'>Sabar.</span>",True)
cells="".join(f'<div><div class="wrap"><div class="f">{b}</div></div><div class="no">{i:02d} · {t} · {ti}</div><div class="vo">“{v}”</div><div class="fx">{x}</div></div>' for i,(t,ti,v,x,b) in enumerate(F,1))
open(f"{ROOT}/boards/storyboard.html","w").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><h1>STORYBOARD v1: "23 Minit" · style MERAH BIRU</h1><div class="sub">1080×1920 · ±85 s (masa sebenar ikut VO) · biru = keluarga / sabar, merah = potong garisan / kehilangan · pill kanan ‘● 11.37 MALAM’ bertukar merah ‘● 4 MAUT’ dari babak 5 · tiada babak pelanggaran, jenazah, gambar budak atau nama pemandu SUV.</div><div class="grid">{cells}</div></body></html>')
vo=" ".join(f[2] for f in F)
open(f"{ROOT}/SCRIPT.md","w").write('# Skrip VO: "23 Minit" (Merah Biru)\n\n| # | Babak | VO |\n|---|---|---|\n'+"".join(f"| {i:02d} | {f[1]} | {f[2]} |\n" for i,f in enumerate(F,1))+f"\n## Untuk rakam ({len(vo.split())} patah perkataan)\n\n{vo}\n\nFakta dan sumber: `research/nahas-yong-peng-segamat-2026.md`\n")
print(len(F),len(vo.split()))
