"""Storyboard "Titah Dijunjung?" (MERAH BIRU). Frames 1080x1920 shown at 0.375.
python3 tools/storyboard.py && node boards/shot.cjs boards/storyboard.html boards/storyboard.png"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(ROOT)
CSS = re.search(r'CSS = r"""(.*?)"""', open(f"{REPO}/bersatu-video/tools/storyboard.py").read(), re.S).group(1)
CSS += """
.q{font:900 74px Inter;line-height:1.12;letter-spacing:-2px}
.src{font:700 28px Inter;line-height:1.35;color:var(--dim)}
.a{position:absolute}
.hl{background:var(--red);color:#fff;padding:0 14px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.hb{background:var(--blue);color:#fff;padding:0 14px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
"""
BLUE, RED, DIM = "#2f6bff", "#e5484d", "#8a93ad"
F = []
def frame(t, title, vo, fx, body): F.append((f"{len(F)+1:02d}", t, title, vo, fx, body))
def blob(c, x, y, r, a=.55): return f'<div class="blob" style="left:{x-r}px;top:{y-r}px;width:{2*r}px;height:{2*r}px;background:radial-gradient(circle,{c} 0,transparent 68%);opacity:{a}"></div>'
def top(txt="● TITAH", red=False):
    st = "background:rgba(229,72,77,.18);border:2px solid rgba(229,72,77,.7)" if red else "background:rgba(47,107,255,.16);border:2px solid rgba(91,140,255,.6)"
    return f'<div class="top"><i></i>TOPIK 2026 · ISU SEMASA</div><div class="clock" style="{st}">{txt}</div>'
def kick(t): return f'<div class="kick">{t}</div>'
def cap(h): return f'<div class="cap">{h}</div>'
def por(f, x, y, s, ring): return f'<div class="por" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;box-shadow:0 0 0 {max(4,s//50)}px {ring},0 0 {s//4}px {ring}88"><img src="../assets/photos/{f}.jpg"></div>'
def glass(x, y, w, h, inner="", extra=""): return f'<div class="glass" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{extra}">{inner}</div>'
def pill(t, k="pb", fs=30, y=None):
    s = f'<span class="pill {k}" style="font-size:{fs}px">{t}</span>'
    return s if y is None else f'<div class="c" style="top:{y}px">{s}</div>'
QM = f'<div class="a" style="left:48px;top:34px;font:900 170px Inter;line-height:1;color:{BLUE}">“</div>'

frame("0:00–0:09", "HOOK: AYAT TANPA NAMA",
  "“Cuba dengar ayat ni. Apabila memerlukan Raja, titah dijunjung. Apabila titah menghalang kepentingan mereka, Raja pula mahu diajar!”",
  "Tiada fade, frame 0 = thumbnail. Nama belum didedahkan: pill ‘SIAPA CAKAP?’. Highlight biru lalu pada ‘titah dijunjung’, highlight merah + hit pada ‘Raja pula mahu diajar!’.",
  blob(BLUE,540,560,520)+top("● SIAPA CAKAP?")+kick("CUBA DENGAR AYAT NI")+
  glass(60,400,960,760,QM+'<div class="a q" style="left:56px;top:176px;width:860px;font-size:68px">Apabila memerlukan Raja, <span class="hb">titah dijunjung.</span><br><br>Apabila titah menghalang kepentingan mereka, <span class="hl">Raja pula mahu diajar!</span></div>')+
  pill("SIAPA CAKAP?","pw",44,1230)+cap("<b>Raja pula</b> <span class='r'>mahu diajar!</span>"))

frame("0:09–0:15", "DEDAH: AKMAL SALEH",
  "“Siapa cakap? Akmal Saleh, Ketua Pemuda UMNO. September lepas, sasarannya pemimpin PH.”",
  "Potret hitam-putih zoom masuk pada ‘Akmal Saleh’, cincin biru menyala. Pill putih nama, kemudian pill biru jawatan. Sumber sebenar di bawah.",
  blob(BLUE,540,660,560)+top("● 10 SEPT")+kick("YANG CAKAP")+por("akmal-wide",250,410,580,BLUE)+
  pill("AKMAL SALEH","pw",54,1045)+pill("KETUA PEMUDA UMNO","pb",30,1172)+
  '<div class="c src" style="top:1290px">Ucapan Dasar Pemuda UMNO, 10 Sept 2026 · UMNO Online</div>'+cap("<span class='k'>Akmal Saleh,</span> Ketua Pemuda UMNO."))

frame("0:15–0:23", "NOVEMBER: ISU NAJIB",
  "“November, isu Najib. Akmal kata, proses mahkamah jangan jadi alasan tangguh titah. Siap nak buat laporan polis.”",
  "Kad laporan dengan logo teks sahaja. Highlight merah lalu pada ‘tidak wajar dijadikan alasan’. Pill ‘LAPORAN POLIS’ hentak macam cop.",
  blob(BLUE,540,560,480)+top("● 7 NOV")+kick("ISU NAJIB")+
  glass(60,420,960,640,por("akmal-sq",50,46,130,BLUE)+
   '<div class="a" style="left:214px;top:62px;font:900 40px Inter">AKMAL SALEH</div><div class="a src" style="left:214px;top:118px">Dilaporkan UMNO Online, 7 Nov 2026</div>'
   '<div class="a" style="left:50px;top:228px;width:860px;font:900 56px Inter;line-height:1.24;letter-spacing:-1px">Rujukan ke mahkamah <span class="hl">tidak wajar dijadikan alasan</span> untuk menangguhkan pelaksanaan titah.</div>')+
  pill("+ LAPORAN POLIS","pr",44,1150)+cap("<b>jangan jadi</b> <span class='r'>alasan</span> tangguh titah"))

frame("0:23–0:31", "24 DISEMBER: TITAH",
  "“24 Disember, Agong bertitah lagi. Semua menteri dan timbalan menteri, kekal dalam kerajaan. Demi kestabilan negara.”",
  "Foto Istana Negara (bukan potret Agong), hitam-putih, Ken Burns perlahan. ‘KEKAL’ besar pop pada perkataannya. Nada hormat: tiada merah, tiada gegar.",
  blob(BLUE,540,560,520)+top("● 24 DIS")+kick("TITAH AGONG")+
  glass(60,410,960,400,'<img src="../assets/photos/istana-crop.jpg" style="width:100%;height:100%;object-fit:cover;object-position:50% 100%;filter:grayscale(1) brightness(1.5)">',"overflow:hidden")+
  '<div class="c" style="top:868px;font:900 44px Inter">SEMUA MENTERI &amp; TIMBALAN MENTERI</div><div class="c big" style="top:940px;color:#5b8cff">KEKAL</div>'+
  pill("DEMI KESTABILAN NEGARA","pw",30,1180)+'<div class="c src" style="top:1300px">Kenyataan Istana Negara · Bernama, 24 Dis 2026</div>'+cap("<span class='k'>kekal</span> <b>dalam</b> kerajaan."))

tiles = "".join(f'<div class="a" style="left:{110+(i%6)*146}px;top:{880+(i//6)*146}px;width:126px;height:126px;border-radius:24px;background:{"rgba(229,72,77,.92)" if i<7 else "rgba(229,72,77,.42)"}"><svg viewBox="0 0 100 100"><circle cx="50" cy="36" r="17" fill="#fff"/><path d="M18 88c2-24 14-33 32-33s30 9 32 33" fill="#fff"/></svg></div>' for i in range(12))
frame("0:31–0:38", "UMNO JAWAB",
  "“UMNO jawab, junjung kasih. Tapi tujuh menteri, lima timbalan menteri, tetap letak jawatan.”",
  "Pill biru ‘JUNJUNG KASIH’ dulu. Pada ‘Tapi’, blob bertukar merah. Nombor 0→12, 7 petak merah terang + 5 merah pudar menyala satu-satu (tik). Pill atas jadi merah dan kekal.",
  blob(RED,540,640,540,.5)+top("● 12 LETAK JAWATAN",True)+kick("JAWAPAN UMNO")+pill("“JUNJUNG KASIH”","pb",38,390)+
  f'<div class="c" style="top:500px;font:900 48px Inter;color:{DIM}">TAPI…</div><div class="c big" style="top:575px;color:{RED};font-size:230px">12</div>'+tiles+
  '<div class="c" style="top:1200px;font:900 40px Inter">7 MENTERI + 5 TIMBALAN</div><div class="c src" style="top:1280px">Asyraf Wajdi Dusuki, Setiausaha Agung · UMNO Online, 24 Dis</div>'+cap("<b>tetap</b> <span class='r'>letak jawatan.</span>"))

def step(y, n, a, b): return glass(60,y,960,230,f'<div class="a" style="left:44px;top:60px;width:110px;height:110px;border-radius:50%;background:{BLUE};font:900 54px/110px Inter;text-align:center">{n}</div><div class="a" style="left:196px;top:56px;font:900 52px Inter;letter-spacing:-1px">{a}</div><div class="a src" style="left:198px;top:130px;font-size:32px">{b}</div>')
frame("0:38–0:44", "HUJAH UMNO",
  "“Hujahnya? Surat dah hantar, ikut Perlembagaan. Keputusan parti, tunggu 9 Januari.”",
  "Bahagian adil: hujah UMNO ditunjuk penuh supaya video tahan bidas. 3 baris kaca slide dari kiri ikut VO.",
  blob(BLUE,540,560,460,.4)+top("● 12 LETAK JAWATAN",True)+kick("HUJAH UMNO")+
  step(420,1,"SURAT DAH HANTAR","Surat rasmi kepada Perdana Menteri")+step(680,2,"IKUT PERLEMBAGAAN","Perkara 43(5) dan 43A(3)")+step(940,3,"TUNGGU 9 JANUARI","Perhimpunan Agung UMNO Khas")+cap("<b>Keputusan parti,</b> <span class='k'>tunggu 9 Januari.</span>"))

frame("0:44–0:49", "SOALAN",
  "“Jadi, bila titah kena pada parti sendiri, apa pula kata Akmal?”",
  "Dua kad: DULU (biru) lawan SEKARANG (merah). Potret di tengah, gelembung ‘…’ menaip dan tak keluar apa-apa.",
  blob(RED,800,700,460,.4)+blob(BLUE,260,700,460,.4)+top("● 12 LETAK JAWATAN",True)+kick("DULU LAWAN SEKARANG")+
  glass(50,410,475,330,f'<div class="a" style="left:40px;top:40px">{pill("DULU","pb",28)}</div><div class="a" style="left:40px;top:140px;width:410px;font:900 46px Inter;line-height:1.18">Titah kena pada PH</div>')+
  glass(555,410,475,330,f'<div class="a" style="left:40px;top:40px">{pill("SEKARANG","pr",28)}</div><div class="a" style="left:40px;top:140px;width:410px;font:900 46px Inter;line-height:1.18">Titah kena pada UMNO</div>')+
  por("akmal-sq",120,830,400,"#fff")+
  '<div class="a" style="left:590px;top:890px;width:330px;height:190px;border-radius:60px 60px 60px 12px;background:#fff;color:#0a0f1f;font:900 120px Inter;line-height:120px;text-align:center;letter-spacing:10px">...</div>'+cap("<b>apa pula kata</b> <span class='k'>Akmal?</span>"))

frame("0:49–0:52", "PRINSIP",
  "“Prinsip yang sama, masih terpakai?”",
  "Teks gergasi, ‘SAMA’ biru bertukar merah pada ‘masih terpakai?’. Tanda soal pop dengan hit.",
  blob(RED,540,700,560,.5)+top("● 12 LETAK JAWATAN",True)+kick("SATU SOALAN JE")+
  f'<div class="c" style="top:500px;font:900 150px Inter;line-height:1;letter-spacing:-5px">PRINSIP<br><span style="color:#5b8cff">SAMA</span></div><div class="c" style="top:850px;font:900 300px Inter;line-height:1;color:{RED};text-shadow:0 0 80px rgba(229,72,77,.5)">?</div>'+cap("<b>masih</b> <span class='r'>terpakai?</span>"))

frame("0:52–0:56", "ENDING, LOOP KE HOOK",
  "“Tak perlu ulas panjang. Hayati balik ayat dia sendiri.”",
  "Kad petikan yang sama dari babak 1 naik semula, kali ini dengan muka dan nama. Berhenti pada susun atur babak 1, jadi loop bersambung.",
  blob(BLUE,540,560,520)+top("● 10 SEPT")+kick("AYAT DIA SENDIRI")+
  glass(60,410,960,760,por("akmal-sq",50,44,130,BLUE)+'<div class="a" style="left:214px;top:60px;font:900 40px Inter">AKMAL SALEH</div><div class="a src" style="left:214px;top:116px">Ucapan Dasar, 10 Sept 2026</div>'
  '<div class="a q" style="left:56px;top:226px;width:850px;font-size:68px">Apabila memerlukan Raja, <span class="hb">titah dijunjung.</span><br><br>Apabila titah menghalang kepentingan mereka, <span class="hl">Raja pula mahu diajar!</span></div>')+
  pill("KAU RASA? KOMEN ↓","pw",38,1240)+cap("<b>Hayati balik</b> <span class='k'>ayat dia sendiri.</span>"))

cells = "".join(f'<div class="cell"><div class="wrap"><div class="f">{b}</div></div><div class="no">{n} · {t} · {ti}</div><div class="vo">{vo}</div><div class="fx">{fx}</div></div>' for n,t,ti,vo,fx,b in F)
open(f"{ROOT}/boards/storyboard.html","w").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><h1>STORYBOARD v1: "Titah Dijunjung?" · style MERAH BIRU</h1><div class="sub">9 babak, anggaran 50–56 s. Masa sebenar ikut voiceover. Semua petikan dalam gambar ada sumber.</div><div class="grid">{cells}</div></body></html>')
