# python3 tools/papan.py STILLS_DIR : writes papan_1..4.html (six shots a page); tools/papan.mjs turns them into pictures
import sys, glob, base64
d = sys.argv[1]; im = sorted(glob.glob(d + "/t*.jpg")); font = base64.b64encode(open("assets/fonts/Anton.woff2", "rb").read()).decode()
S = [("Kalau kau sesat dalam hutan", "*SESAT*", "", "Dia meredah hutan waktu senja, langkah makin perlahan."),
("…dan hari makin gelap, berhenti. Tempat kau berdiri tu, rumah kau malam ni.", "*BERHENTI*", "", "Kaki berhenti. Parang dipacak ke tanah."),
("Tapi tanah hutan basah.", "TANAH *BASAH*", "", "Tapak tangan tekan tanah, air keluar."),
("Kau baring, dia sedut haba badan kau.", "*SEDUT HABA*", "", "Belah: haba (oren) turun dari badan ke dalam tanah."),
("Jadi kau ikat kayu jadi pelantar.", "JADI PELANTAR", "PELANTAR", "Kayu disusun satu-satu, diikat rotan."),
("Badan kau tak sentuh tanah lagi.", "TAK SENTUH TANAH", "", "Belah: dia di atas, udara lalu di bawah."),
("Tapi hujan turun, tembus celah daun.", "*TEMBUS*", "", "Titisan jatuh ke muka, dia pejam mata."),
("Jadi kau pasang bumbung condong, daun palma berlapis-lapis.", "BERLAPIS-LAPIS", "", "Daun disusun dari bawah ke atas."),
("Air lari ke belakang.", "AIR LARI", "", "Belah: air (putih) meluncur turun ikut cerun."),
("Tapi pelantar tu terbuka di bawah. Angin sejuk masuk,", "*ANGIN SEJUK*", "", "Belah: angin (biru) masuk bawah pelantar, naik ke badan."),
("nyamuk pun ikut.", "*NYAMUK*", "", "Dia menggigil dan tepuk lengan."),
("Jadi kau belah kayu mati. Luar basah, dalam masih kering.", "DALAM MASIH KERING", "TERAS KERING", "Parang belah kayu, teras cerah nampak."),
("Api hidup.", "API HIDUP", "", "Api membesar, muka dia disinari cahaya oren."),
("Tapi bumbung tu rendah. Asap terperangkap,", "*TERPERANGKAP*", "", "Belah: asap memenuhi ruang bawah bumbung."),
("mata kau pedih.", "MATA PEDIH", "", "Dia pejam mata, kibas asap."),
("Jadi kau tinggikan bahagian depan.", "TINGGIKAN DEPAN", "", "Dia tolak palang depan, bumbung naik."),
("Asap naik ikut cerun, dan keluar.", "DAN KELUAR", "", "Belah: asap merayap ikut cerun, lepas ke atas."),
("Tapi bila depan terbuka luas, haba pun lari sekali.", "HABA *LARI*", "", "Belah: haba (oren) hilang ke hutan gelap."),
("Jadi kau susun dinding kayu di belakang api.", "DINDING KAYU", "PEMANTUL HABA", "Kayu disusun melintang di seberang api."),
("Haba terpantul balik pada kau.", "TERPANTUL BALIK", "", "Belah: haba kena dinding, berpatah balik ke badan."),
("Kayu basah pun kering, sedia untuk dibakar.", "SEDIA DIBAKAR", "", "Wap naik dari dinding kayu, sebatang masuk api."),
("(senyap sekejap)", "", "", "Luas: satu cahaya kecil dalam hutan gelap. Bunyi hujan dan api."),
("Esok pagi, orang yang mencari lebih cepat jumpa kau.", "LEBIH CEPAT JUMPA", "", "Kabus pagi. Lampu suluh bergerak celah pokok."),
("Sebab malam tadi, kau tak berjalan. Sekarang, kau tahu dok?", "TAHU DOK?", "", "Dia bangun, angkat muka. Kamera undur, 2 saat bunyi hutan.")]
css = "@font-face{font-family:A;src:url(data:font/woff2;base64,%s)}*{box-sizing:border-box}body{margin:0;width:1560px;background:#12181a;color:#f4f1ea;font-family:'Liberation Sans',Arial,sans-serif;padding:36px}h1{font:400 44px A;margin:0 0 26px;display:flex;justify-content:space-between}h1 span{color:#9fb0ad;font:400 24px 'Liberation Sans'; align-self:end}.g{display:grid;grid-template-columns:repeat(3,1fr);gap:30px 24px}.f{position:relative;aspect-ratio:9/16;background-size:cover;overflow:hidden}.c{position:absolute;left:0;right:0;top:74%%;text-align:center;font:400 42px A;-webkit-text-stroke:6px #0b0b0b;paint-order:stroke fill}.c b{font-weight:400;color:#F5C330}.n{position:absolute;left:0;top:0;background:#12181a;padding:4px 14px 8px;font:400 34px A}.l{position:absolute;right:16px;top:16px;background:#0b0b0bcc;padding:6px 12px;font:400 20px A;letter-spacing:.5px}.v{font-size:25px;line-height:1.3;margin:14px 0 6px;min-height:65px;font-weight:700}.d{font-size:21px;line-height:1.35;color:#b4c0bd;min-height:57px}" % font
def cap(c):
    o, y = "", 0
    for p in c.split("*"): o += f"<b>{p}</b>" if y else p; y ^= 1
    return o
for pg in range(4):
    h = ""
    for i in range(pg * 6, pg * 6 + 6):
        v, c, l, q = S[i]; b = base64.b64encode(open(im[i], "rb").read()).decode()
        h += f"<div><div class=f style='background-image:url(data:image/jpeg;base64,{b})'><div class=n>{i+1}</div>" + (f"<div class=l>Label: {l}</div>" if l else "") + f"<div class=c>{cap(c)}</div></div><div class=v>{v}</div><div class=d>{q}</div></div>"
    open(f"{d}/papan_{pg+1}.html", "w").write(f"<meta charset=utf-8><style>{css}</style><h1>Satu Malam Dalam Hutan<span>Papan cerita {pg+1} / 4</span></h1><div class=g>{h}</div>")
