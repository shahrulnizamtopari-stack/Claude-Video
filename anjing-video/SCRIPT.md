# Kena kejar anjing, nok buat guane? (siri "Kalau kena, nok buat guane?", episod 1)

9:16, 75.2 saat, 30 potongan. Gaya: **macam Zack D. Films** (siang, terang, potongan setiap 2-4 saat, kamera sentiasa bergerak, tunjuk terus apa yang
disebut, tiada HUD atau kad nombor). Papan cerita: `boards/storyboard.jpg`. Status: **versi akhir**: VO Ganu dari pengguna (74.5 s), sari kata bahasa Melayu biasa (`assets/timing.js`).

Muzik: "Suspense Dark" (ArctSound) dari pengguna, 57.7 s, tiada suara, tidak disimpan dalam repo. Hentakan: 0.6, 8.6, 16.6, 24.6, 32.6, 40.6, 48.6 s.

Muzik dipotong ikut babak supaya hentakan jatuh tepat pada potongan; senyap pada babak denda, petikan lawak pada j1, j5, j4 dan s18b.

## Untuk dirakam: loghat Ganu (satu perenggan)
Kalu anjing kejar mung, jangang lari! Sebab anjing ade naluri mengejar. Mung lari, mung jadi mangse dia. Dan dia, lagi laju dari mung. Greyhound pong buleh potong Usain Bolt. Mung? Lari ke kedai pong semput. Jadi, berhenti. Rapakkang kaki. Lipat tangang ke dade, tundok, tengok tanoh. Jangang jerik, jangang tenung mate dia. Bagi dia, mung doh jadi pokok. Dia mari hidu mung, biar je. Kalu dia angkak kaki... redha je lah. Selalunye, dia bosang. Bila dia gi, undur slow-slow. Nok ketok dia dengang kayu? Ade orang kene kejar, dia kejar balik, ketok anjing tu. Kene dende, duwe puluh tige ribu! Kayu tu, buat penghadang je. Tapi kalu dia terkang, mung jatoh? Jadi batu. Meringkok, diang. Duwe tangang, tutup tengkok dengang leher. Kena gigit? Air liur dia buleh bawok rabies. Virus tu merayak ikut saraf, sapa ke otok. Bila gejale keluar, hampir mesti mati. Jadi, basuh dengang sabung, lime belah minit. Ye, lagi lame dari mung mandi. Pahtu, terus gi klinik. Hantar ke member mung, hok napok anjing je, terus pecut!

## Versi bahasa biasa
Kalau anjing kejar kau, jangan lari! Sebab anjing ada naluri mengejar. Kau lari, kau jadi mangsa dia. Dan dia lagi laju dari kau. Greyhound pun boleh potong Usain Bolt. Kau? Lari ke kedai pun semput. Jadi, berhenti. Rapatkan kaki. Lipat tangan ke dada, tunduk, tengok tanah. Jangan jerit, jangan tenung mata dia. Bagi dia, kau dah jadi pokok. Dia datang hidu kau, biar je. Kalau dia angkat kaki... redha je lah. Selalunya, dia bosan. Bila dia pergi, undur perlahan-lahan. Nak ketuk dia guna kayu? Ada orang kena kejar, dia kejar balik, ketuk anjing tu. Kena denda, dua puluh tiga ribu! Kayu tu, buat penghadang je. Tapi kalau dia terkam, kau jatuh? Jadi batu. Meringkuk, diam. Dua tangan tutup tengkuk dan leher. Kena gigit? Air liur dia boleh bawa rabies. Virus tu merayap ikut saraf, sampai ke otak. Bila gejala keluar, hampir pasti maut. Jadi, basuh dengan sabun, 15 minit. Ya, lagi lama dari kau mandi. Lepas tu, terus pergi klinik. Hantar kat member kau, yang nampak anjing je, terus pecut!

## Kod
`assets/sdf.js` (badan licin dari medan jarak), `human.js` dan `dog.js` (watak), `rig.js` (tulang), `moves.js` (lari, jalan, galop), `world.js` (lorong kampung, kulit
tembus cahaya, AO, kabur kedalaman dan gerakan), `film.js` (30 babak, semuanya fungsi masa), `timing.js` (potongan dan sari kata), `overlay.html` (lapisan sari kata).
1. Semak: `bash tools/preflight.sh DIR` (3 gambar penuh setiap babak); versi kecil: `node tools/render.mjs DIR 216 384 30 K 4`, kemudian `python3 tools/scan.py DIR 30`.
2. Plat: `for k in 0 1 2 3; do node tools/render.mjs renders/plate 1080 1920 30 $k 4 & done` (sejam lebih, boleh sambung semula).
3. Teks: `node tools/overlay.mjs renders/text 0 2256`. Bunyi: `python3 tools/make_audio.py VO.wav MUZIK.mp3`. Gabung: `bash tools/final.sh`.

Tukar sari kata sahaja: ulang langkah 3, plat tak perlu dilukis semula. VO dan muzik tidak disimpan dalam repo.

## Fakta dan sumber
| Fakta | Sumber |
|---|---|
| 17,343 kes gigitan anjing pada 2025 (2024: 15,786; Jan–Ogos 2026: 12,422). 17,343 ÷ 365 = 47.5 | Jawapan Parlimen KPKT, data KKM, melalui [SAYS](https://says.com/my/seismik/berita/lebih-12000-kes-gigitan-anjing-direkodkan-di-seluruh-negara-dari-januari-hingga-ogos-2026) (memetik Harian Metro) |
| Naluri anjing mengejar orang yang lari. Jangan jerit, elak pandang mata, diam sampai dia pergi, kemudian undur perlahan | [USPS / UPU](https://upu.int/en/news/2020/12/usps-steps-on-how-to-avoid-being-bitten) |
| Anjing bertindak balas pada gerakan, bunyi dan pandangan mata. "Be a Tree": lipat tangan, tunduk; lebih besar kemungkinan dia hidu dan pergi. "Be a Rock": meringkuk, tangan keliling tengkuk, jangan gerak | [Pet Professional Guild / HSSAZ (PDF)](https://hssaz.org/wp-content/uploads/2020/05/24-Bite-Safety.pdf) |
| Jangan lari, jadi macam pokok (kaki rapat, siku ke dada). Kalau jatuh: tangan atas kepala dan tengkuk | [Children's Hospital of Philadelphia](https://www.chop.edu/centers-programs/injury-prevention-program/dog-bite-prevention) |
| Basuh dengan sabun dan air mengalir sekurang-kurangnya 15 minit, dapatkan rawatan segera | [WHO](https://www.who.int/news-room/fact-sheets/detail/rabies), [KKM melalui The Star, Mac 2026](https://www.thestar.com.my/news/nation/2026/03/05/latest-rabies-fatality-had-no-clear-bite-wound-says-dzulkefly) |
| Bila gejala keluar, rabies hampir 100% membawa maut; virus menuju sistem saraf pusat | [WHO](https://www.who.int/news-room/fact-sheets/detail/rabies) |
| Rabies di Malaysia: 97 kes, 90 kematian, 2017 hingga 12 Okt 2026; ada satu kes di Kedah | [The Star, 22 Okt 2026](https://www.thestar.com.my/news/nation/2026/10/22/seven-rabies-deaths-recorded-in-malaysia-so-far-this-year-says-dvs-director) |
| Greyhound: puncak sekurang-kurangnya 69 km/j. Usain Bolt: puncak 44.72 km/j | [Wikipedia *Greyhound*](https://en.wikipedia.org/wiki/Greyhound), [*Footspeed*](https://en.wikipedia.org/wiki/Footspeed) |
| Ampang, Dis 2022: seorang lelaki dikejar anjing sampai jatuh dan luka, dia kejar balik sampai masuk rumah tuan anjing dan pukul dengan kayu sampai berdarah; mengaku salah, denda RM23,000 (Akta Kebajikan Haiwan 2015, s. 29(1)(a)) | [Sinar Harian](https://www.sinarharian.com.my/article/235213/berita/semasa/buruh-pukul-anjing-guna-kayu-didenda-rm23000), [Utusan](https://www.utusan.com.my/berita/2022/12/warga-emas-pukul-anjing-didenda-rm23000/) |
| Letak sesuatu antara kau dan anjing (beg, basikal, baju) sebagai penghadang | [USPS / UPU](https://upu.int/en/news/2020/12/usps-steps-on-how-to-avoid-being-bitten), [LA County, PDF](https://file.lacounty.gov/SDSInter/ceo/rmo/1204042_SafetyBulletin-PreventingDogBites-2026.pdf) |
| Atas motor (episod sambungan): perlahan sikit, kemudian pecut bila dekat; jangan tendang | [SGI Motorcycle Handbook](https://sgi.sk.ca/motorcycle/-/knowledge_base/motorcycle-handbook/animals) |

## Percanggahan antara sumber
- Bila jatuh: CHOP kata meniarap lurus (macam balak), Pet Professional Guild kata meringkuk (macam batu). Dua-dua sepakat: lindung tengkuk, diam. Kita pilih "batu".
- Harvard kata boleh sebut "no" atau "go home" dengan suara tegas; Pet Professional Guild kata senyap. Kita pilih senyap.
- Pukul balik: DVM360 kata jangan sesekali pukul; Women's Running petik pakar yang kata lawan balik dan guna kayu kalau dah betul-betul diserang. Skrip cuma kata "penghadang".

## Jangan sebut
- "Confirm selamat". Guna "selalunya". Nasihat ini kurang diuji untuk sekumpulan anjing liar yang sudah menyerang.
- Pukul, tendang atau racun anjing. Baka tertentu "jahat". Kes mangsa sebenar dengan nama.
- "Pukul anjing masa pertahankan diri salah di sisi undang-undang." Kes RM23,000 ialah pukul **lepas** anjing tu dah lari. Mesti sebut "kejar balik".
- Nama lelaki dalam kes tu. Surat denda dalam video ialah prop, bukan dokumen sebenar.
- Babak pandangan anjing, orang jadi pokok, saiz virus dan titik merah pada saraf ialah ilustrasi. Bentuk virus rabies memang macam peluru.
- Nombor kes gigitan dan kelajuan (km/j) tak dipakai dalam draf 3 (nombor di jadual untuk rujukan).
