# Kawan kena karan, nok buat guane? (siri "Kalau kena, nok buat guane?", episod 2)

9:16, 67.6 saat, 39 potongan. Gaya sama macam `anjing-video/` (style kalau kena). Status: **video akhir siap** (`renders/kawan-kena-karan.mp4`, tak disimpan dalam git).

Watermark: "Tahu Dok", putih 60 %, kiri atas (x 60, y 242, 44 px), sepanjang video. Duduk dalam lapisan sari kata (`overlay.html`), jadi boleh ubah tanpa render semula 3D. Contoh: `boards/watermark.jpg`.

## Untuk dirakam: loghat Ganu (satu perenggan)
Kawang mung kene karang, jangang tarik dia! Dia menggeletor tu, bukang joget. Dia nok lepah, tapi dok buleh. Arus buak tangang dia genggang sendiri. Mung pegang dia? Arus masuk badang mung pulok. Haa, duwe-duwe joget. Pernoh jadi, hok nolong pong ikut mati. Jadi, tutup suis dulu. Dok jumpe? Tutup suis utame. Tangang mesti kering. Dok buleh tutup jugok? Cari kayu kering. Ingat kayu hari tu? Haa, hari ni baru buleh guna. Tapi tolok wayar, bukang ketok kawang. Jangang guna besi, jangang guna bende basoh. Tapi kalu wayar tiang letrik putuh, kayu pong dok jalang. Duduk jauh-jauh. Doh lepah? Tengok dia nafah ke dok. Dok nafah? Telefong sembilang sembilang sembilang, tekang tengoh dade. Kuak, laju. Laju mane? Ikut lagu Baby Shark. Serius, ade hospital letok lagu tu dalang senarai. Jangang berhenti, sapa ambulans mari. Dia bangung, napok okey? Bawok gi hospital jugok. Arus buleh kacau jatung. Bende mula-mula dia tanye... fong aku cah penuh dok? Hantar ke member mung, hok suke cabuk plug tangang basoh!

## Versi bahasa biasa (untuk sari kata)
Kawan kau kena karan, jangan tarik dia! Dia menggeletar tu, bukan joget. Dia nak lepas, tapi tak boleh. Arus buat tangan dia menggenggam sendiri. Kau pegang dia? Arus masuk badan kau pulak. Haa, dua-dua joget. Pernah jadi, yang menolong pun ikut maut. Jadi, tutup suis dulu. Tak jumpa? Tutup suis utama. Tangan mesti kering. Tak boleh tutup juga? Cari kayu kering. Ingat kayu hari tu? Haa, hari ni baru boleh guna. Tapi tolak wayar, bukan ketuk kawan. Jangan guna besi, jangan guna benda basah. Tapi kalau wayar tiang elektrik putus, kayu pun tak jalan. Duduk jauh-jauh. Dah lepas? Tengok dia bernafas ke tidak. Tak bernafas? Telefon 999, tekan tengah dada. Kuat, laju. Laju mana? Ikut lagu Baby Shark. Serius, ada hospital letak lagu tu dalam senarai. Jangan berhenti, sampai ambulans datang. Dia bangun, nampak okey? Bawa pergi hospital juga. Arus boleh kacau jantung. Benda mula-mula dia tanya... telefon aku cas penuh tak? Hantar kat member kau, yang suka cabut plug tangan basah!

## Buat semula
VO dan muzik daripada pengguna tak disimpan dalam git. Masa potongan dan sari kata: `assets/timing.js`.
1. Gambar saiz penuh, 3 setiap babak: `bash tools/preflight.sh DIR`. Imbas semua frame: `python3 tools/scan.py DIR 30 odd.jpg`.
2. Plate tanpa tulisan: `bash tools/plate.sh 4` (lebih kurang sejam setengah; satu browser baru setiap babak supaya memori tak penuh; boleh henti dan sambung).
3. Sari kata dan watermark: `node tools/overlay.mjs renders/text 0 2028`.
4. Bunyi: `python3 tools/make_audio.py VO.wav MUZIK.mp3` (-14 LUFS). Disko dan rentak CPR 120 seminit dibuat sendiri.
5. Cantum: `bash tools/final.sh` (juga buat salinan kecil `-upload.mp4`).

Kalau ubah satu babak, padam frame babak tu sahaja dalam `renders/plate`, kemudian ulang langkah 2 dan 5.

## Babak
Senarai asal 18 babak; papan cerita pecahkan jadi 23, video akhir 39 potongan (`k01`–`k23c` dalam `assets/film.js`). Prop baru dalam `assets/props.js`. Lukis semula: `node tools/shot.mjs DIR 540 960 k01:0.5,…`, kemudian `node tools/board.mjs DIR`.
| # | Suara | Gambar | Lawak |
|---|---|---|---|
| 1 | jangan tarik dia | Kawan baju oren (dari episod 1) genggam wayar koyak, menggeletar; tangan kita hampir pegang, beku | |
| 2 | bukan joget | Badan penuh menggeletar; lampu disko muncul sekejap, padam | ya |
| 3 | tangan genggam sendiri | X-ray tangan: arus masuk, otot jari tarik tutup | |
| 4 | arus masuk badan kau | X-ray dua badan: arus lalu dari kawan ke penyelamat | |
| 5 | dua-dua joget | Dua orang menggeletar serentak, seirama | ya |
| 6 | yang menolong pun ikut maut | Dua pasang selipar kosong atas lantai. Muzik senyap, tiada lawak | |
| 7 | tutup suis, suis utama, tangan kering | Tangan lap pada baju, petik suis soket, kotak suis utama jatuh "OFF" | |
| 8 | cari kayu; kayu hari tu | Kayu episod 1 turun dari langit dengan cahaya; anjing coklat tengok | ya |
| 9 | tolak wayar, bukan ketuk kawan | Kayu tolak wayar dari tangan; kawan tunduk takut kena ketuk | ya |
| 10 | jangan besi, jangan basah | Batang besi dan mop basah, percikan pada dua-dua | |
| 11 | wayar tiang putus | Wayar atas jalan memercik; kayu dibuang, orang undur jauh | |
| 12 | bernafas ke tidak | Dekat dada, telinga rapat ke mulut | |
| 13 | 999, tekan tengah dada | Dua tangan tekan; x-ray jantung dipam | |
| 14 | Baby Shark | Tekanan ikut rentak; jerung mainan angguk sekali. Lagu asal **tidak** dimainkan (hak cipta) | ya |
| 15 | sampai ambulans | Peluh menitik, lampu ambulans | |
| 16 | bawa ke hospital, kacau jantung | Kawan bangun ibu jari ke atas; x-ray jantung, garis nadi tersasar | |
| 17 | cas penuh tak? | Atas pengusung dia hulur telefon: bateri 3% | ya |
| 18 | cabut plug tangan basah | Orang baru keluar bilik air, tangan menitik, jari hampir plug. Semua toleh tengok dia | ya |

## Fakta dan sumber
| Fakta | Sumber |
|---|---|
| Jangan sentuh orang yang masih kena arus; tutup punca elektrik dulu. Kalau tak boleh, guna benda kering yang tak alirkan elektrik | [Mayo Clinic](https://www.mayoclinic.org/first-aid/first-aid-electrical-shock/basics/art-20056695) (petikan carian), [Better Health, Victoria](https://betterhealth.vic.gov.au/health/healthyliving/electric-shock) ("wooden broom handle") |
| 10–20 mA: tak boleh lepaskan. Otot yang tutup jari lebih kuat dari yang buka. Tangan penyelamat pun boleh tergenggam sekali. 100–300+ mA: jantung boleh berdenyut kacau, selalunya maut | [OpenStax College Physics 20.6](https://openstax.org/books/college-physics/pages/20-6-electric-hazards-and-the-human-body) |
| Penolong pun ikut maut: Kajang, 30 Sept 2022, dua beradik; yang kedua kena semasa cuba selamatkan yang pertama | [Sinar Harian](https://www.sinarharian.com.my/article/223798/berita/semasa/dua-beradik-maut-terkena-renjatan-elektrik) |
| Pastikan kawasan kering sebelum matikan suis utama | [TNB 2026 (PDF)](https://www.tnb.com.my/assets/files/2026_Panduan_Keselamatan_Elektrik_BM.pdf) |
| Wayar putus: jangan dekat, jangan sentuh; TNB CareLine 15454 | [TNB](https://www.tnb.com.my/residential/your-safety) (petikan carian) |
| Hands-only CPR; 100–120 tekanan seminit, dalam 5–6 cm; telefon 999 | [DoctorOnCall](https://www.doctoroncall.com.my/health-centre/kesihatan-jantung/cara-cpr), [Cleveland Clinic](https://health.clevelandclinic.org/life-saving-beats-how-cpr-songs-make-a-difference) (petikan carian) |
| "Baby Shark" dalam senarai lagu untuk CPR | [AdventHealth](https://www.adventhealth.com/blogs/stayin-alive-best-songs-cpr) (rangkaian hospital di Amerika; petikan carian) |
| Kena renjatan ringan pun, jumpa doktor untuk periksa jantung | [Better Health, Victoria](https://betterhealth.vic.gov.au/health/healthyliving/electric-shock) |

## Percanggahan antara sumber
- Jarak dari wayar voltan tinggi: 6 m (Mayo), 8–10 m (Victoria), 10 m (Palang Merah Belgium), 18 m (Kanada). Skrip cuma kata "jauh-jauh".
- Merck Manual kata orang tanpa gejala selalunya tak perlu ujian. Kita ikut nasihat yang lebih selamat: pergi periksa.

## Jangan sebut
- "Kayu confirm selamat". Kayu mesti kering, dan untuk elektrik rumah sahaja.
- "Pakai selipar mesti selamat". Belum ada sumber.
- Nama, umur atau gambaran mangsa Kajang. Babak 6 tiada lawak.
- "KKM suruh guna Baby Shark". Senarai tu dari hospital di Amerika.
