#!/usr/bin/env python3
"""tools/build_story.py -> assets/story.js + assets/words.js. Edit the script HERE.
In `vo`: | ends a caption line, *word is yellow, ^word gives key time K[i] (shot number, in order: K[i][0], K[i][1]...).
Times are estimated until assets/transcript_words.json exists ([start,end,word] with the same number of words as the script)."""
import json, os, re
A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/")
I = "!"  # illustration credit
SH = [
 dict(room="hangar", tag="KES DADAH / TUDM", h=["GUNA ASET", "TENTERA?"], cr=I, vo="Dadah didakwa ^diseludup | guna *aset *^tentera."),
 dict(room="undi", tag="SIASATAN / DANA POLITIK", h=["DUIT DADAH", "MASUK POLITIK?"], cr=I, wipe=1, vo="Sekarang, polis siasat: | ada tak *^duitnya | masuk ke *^politik?"),
 dict(room="beg", tag="PANGKALAN UDARA SUBANG", h=["HAMPIR 97 KILO", "SYABU"], cr=I, wipe=1, vo="Tujuh belas ^November, | di Pangkalan Udara Subang, | hampir *^sembilan *puluh *tujuh *kilo | syabu dijumpai."),
 dict(room="timbun", tag="JUMLAH RAMPASAN / KES INI", h=["LEBIH", "SATU TAN"], cr=I, vo="Kini, jumlah ^rampasan | lebih *satu *^tan. | Nilainya hampir | lima puluh tujuh *^juta *ringgit."),
 dict(room="orang", tag="SETAKAT 2 JANUARI 2027", h=["38 DITAHAN", "13 DIDAKWA"], cr=I, vo="*^Tiga *puluh *lapan orang | dah ditahan. | *^Tiga *belas dah didakwa."),
 dict(room="susuk", tag="NAMA YANG JADI TUMPUAN", h=["SIAPA", "DEVID UDIN?"], cr=I, wipe=1, vo="Satu nama jadi tumpuan: | *^Devid *Udin. | Bekas ^Timbalan Ketua | UMNO Bahagian Kalabakan, Sabah."),
 dict(map=1, tag="9 DISEMBER 2026", h=["DITANGKAP", "DI TARAKAN"], cr="Peta: Natural Earth", vo="Dia ^ditangkap | di *^Tarakan, Indonesia."),
 dict(room="sel", tag="STATUS / SEJAK 28 DISEMBER", h=["DITAHAN", "BAWAH SOSMA"], cr=I, vo="Dan kini ^ditahan | di bawah *^SOSMA."),
 dict(bg=["parlimen.jpg","50% 50%",1.2,1.1,0,1], tag="JAWAPAN / UMNO SABAH", h=["BUKAN LAGI", "AHLI"], cr="Parlimen Malaysia · CEphoto, Uwe Aranas · CC BY-SA 3.0", wipe=1, vo="UMNO Sabah kata, | dia *bukan *^lagi *ahli."),
 dict(bg=["parlimen.jpg","40% 40%",1.1,1.2,0,1], tag="PARTI HARAPAN RAKYAT SABAH", h=["PERMOHONAN", "BELUM LULUS"], cr="Parlimen Malaysia · CEphoto, Uwe Aranas · CC BY-SA 3.0", vo="Parti Harapan Rakyat pula kata, | permohonannya | *belum *^diluluskan."),
 dict(bg=["court.jpg","50% 40%",1.25,1.15,0,1], tag="KENAPA / POLITIK?", h=["TRANSKRIP", "TULAR"], cr="Kompleks Mahkamah KL · Renek78 · CC BY-SA 4.0", wipe=1, vo="Kenapa timbul ^politik? | Satu *transkrip *^tular, | didakwa perbualan dia | dengan ^penyiasat Indonesia."),
 dict(bg=["court.jpg","50% 40%",1.15,1.25,0,1], tag="AWAS / DAKWAAN", h=["BELUM", "DISAHKAN"], cr="Kompleks Mahkamah KL · Renek78 · CC BY-SA 4.0", cont=1, vo="Tapi kesahihannya | *belum *^disahkan."),
 dict(room="papan", tag="2 JANUARI / BUKIT AMAN", h=["POLIS SIASAT", "KEMUNGKINAN"], cr=I, wipe=1, vo="Polis kini siasat | ^kemungkinan *dana *^politik."),
 dict(room="kosong", tag="SETAKAT INI", h=["TIADA PARTI", "DINAMAKAN"], cr=I, vo="Tapi setakat ini, | *tiada *^parti, | dan *tiada *^penerima, | yang dinamakan."),
 dict(room="beku", tag="SEKSYEN 44 / AMLA", h=["ASET BOLEH", "DIBEKUKAN"], cr=I, wipe=1, vo="Tapi ini ^bukan main-main. | Aset berkaitan | boleh *^dibekukan."),
 dict(bg=["parlimen.jpg","50% 50%",1.1,1.2,0,1], tag="SEKSYEN 13 / AKTA PERTUBUHAN", h=["PENDAFTARAN", "BOLEH BATAL"], cr="Parlimen Malaysia · CEphoto, Uwe Aranas · CC BY-SA 3.0", vo="Dan *kalau *^terbukti | ada parti terlibat, | pendaftarannya | boleh *^dibatalkan."),
 dict(room="gelap", tag="KALAU TERBUKTI", h=["DI-HARAM-KAN", "DI-BUBAR-KAN"], cr=I, wipe=1, vo="Parti itu boleh | *^diharamkan. | Atau *^dibubarkan."),
 dict(room="buai", tag="YANG JADI MANGSA", h=["ANAK-ANAK", "KITA"], cr=I, wipe=1, vo="Sebab di hujung | setiap ^kilo dadah, | ada *^anak orang | yang *^hancur."),
 dict(room="buai2", tag="SUARA ANDA", h=["SIAPA PATUT", "JAWAB?"], cr=I, cont=1, vo="Jadi, siapa | patut *^jawab? | ^Komen."),
]
toks = []; caps = []; hot = []; first = []; K = []
for i, s in enumerate(SH):
    first.append(len(toks)); K.append([])
    for line in s["vo"].split("|"):
        a = len(toks)
        for w in line.split():
            m = re.match(r"[*^]*", w).group()
            if "*" in m: hot.append(len(toks))
            if "^" in m: K[i].append(len(toks))
            toks.append(w[len(m):])
        caps.append([a, len(toks) - 1])
if os.path.exists(A + "transcript_words.json"):
    W = json.load(open(A + "transcript_words.json")); assert len(W) == len(toks), (len(W), len(toks))
    W = [[a, b, t] for (a, b, _), t in zip(W, toks)]
else:  # estimate: syllables plus pauses
    W = []; t = .15
    for w in toks:
        d = .1 + .125 * max(1, len(re.findall(r"[aeiouAEIOU]+", w))); W.append([round(t, 2), round(t + d, 2), w]); t += d + .03 + (.42 if w[-1] in ".?" else .22 if w[-1] in ",:" else 0)
S = [0] + [round(W[f][0] - .1, 2) for f in first[1:]]; DUR = round(W[-1][1] + 2.2, 2)
out = dict(S=S, WIPES=[S[i] for i, s in enumerate(SH) if s.get("wipe")], K=[[W[k][0] for k in r] for r in K], end=W[-1][0], CAPS=caps, HOT=hot,
           SHOTS=[{k: v for k, v in s.items() if k not in ("wipe",)} for s in SH])
open(A + "story.js", "w").write("// built by tools/build_story.py\nwindow.STORY = {\n  DUR: %s,\n" % DUR + "".join("  %s: %s,\n" % (k, json.dumps(v, ensure_ascii=False)) for k, v in out.items()) + "};\n")
open(A + "words.js", "w").write("window.WORDS = " + json.dumps(W, ensure_ascii=False) + ";\n")
h = os.path.join(A, "..", "index.html")
if os.path.exists(h): x = open(h).read(); open(h, "w").write(re.sub(r'data-duration="[\d.]+"', f'data-duration="{DUR}"', x))
print(len(toks), "words", DUR, "s", S)
