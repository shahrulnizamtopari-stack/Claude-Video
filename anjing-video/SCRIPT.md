# Kena kejar anjing, nok buat guane? (siri "Kalau kena, nok buat guane?", episod 1)

9:16, lebih kurang 52 saat. Gaya: **macam Zack D. Films** (siang, terang, potongan setiap 2-4 saat, kamera sentiasa bergerak, tunjuk terus apa yang
disebut, tiada HUD atau kad nombor). Papan cerita: `boards/storyboard.jpg`. Status: **draf 2, tunggu kelulusan papan cerita dan rakaman VO**.

Muzik: "Suspense Dark" (ArctSound) dari pengguna, 57.7 s, tiada suara, tidak disimpan dalam repo. Hentakan: 0.6, 8.6, 16.6, 24.6, 32.6, 40.6, 48.6 s.

## Untuk dirakam: loghat Ganu (satu perenggan)
Kalu anjing kejar mung, jangang lari! Sebab anjing ade naluri mengejar. Mung lari, mung jadi mangse dia. Dan dia, lagi laju dari mung. Jadi, berhenti. Rapakkang kaki. Lipat tangang ke dade, tundok, tengok tanoh. Jangang jerik, jangang tenung mate dia. Bagi dia, mung doh jadi pokok. Dia mari hidu mung, biar je. Selalunye, dia bosang. Bila dia gi, undur slow-slow. Tapi kalu dia terkang, mung jatoh? Jadi batu. Meringkok, diang, jangang lawang. Duwe tangang, tutup tengkok dengang leher. Kena gigit? Air liur dia buleh bawok rabies. Virus tu merayak ikut saraf, sapa ke otok. Bila gejale keluar, hampir mesti mati. Jadi, basuh dengang sabung, air paip, lime belah minit. Pahtu, terus gi klinik. Hantar ke member mung, hok napok anjing je, terus pecut!

## Versi bahasa biasa
Kalau anjing kejar kau, jangan lari! Sebab anjing ada naluri mengejar. Kau lari, kau jadi mangsa dia. Dan dia lagi laju dari kau. Jadi, berhenti. Rapatkan kaki. Lipat tangan ke dada, tunduk, tengok tanah. Jangan jerit, jangan tenung mata dia. Bagi dia, kau dah jadi pokok. Dia datang hidu kau, biar je. Selalunya, dia bosan. Bila dia pergi, undur perlahan-lahan. Tapi kalau dia terkam, kau jatuh? Jadi batu. Meringkuk, diam, jangan lawan. Dua tangan tutup tengkuk dan leher. Kena gigit? Air liur dia boleh bawa rabies. Virus tu merayap ikut saraf, sampai ke otak. Bila gejala keluar, hampir pasti maut. Jadi, basuh dengan sabun dan air paip, 15 minit. Lepas tu, terus pergi klinik. Hantar kat member kau, yang nampak anjing je, terus pecut!

## Kod
`assets/sdf.js` (badan licin dari medan jarak), `human.js` dan `dog.js` (watak ikut pose), `world.js` (lorong kampung siang/malam, kabur kedalaman, pandangan
anjing), `shots.js` (20 babak). `node tools/shot.mjs DIR 1080 1920 all`, kemudian `node tools/board.mjs DIR`.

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
| Laju: anjing biasa 24–32 km/j, orang biasa pecut 19–24 km/j. Sumber umum dan tak sekata, jadi letak "anggaran" | Ringkasan carian sahaja (Rover, Wikipedia *Footspeed*); **buka dan sahkan sebelum render** |
| Atas motor (episod sambungan): perlahan sikit, kemudian pecut bila dekat; jangan tendang | [SGI Motorcycle Handbook](https://sgi.sk.ca/motorcycle/-/knowledge_base/motorcycle-handbook/animals) |

## Percanggahan antara sumber
- Bila jatuh: CHOP kata meniarap lurus (macam balak), Pet Professional Guild kata meringkuk (macam batu). Dua-dua sepakat: lindung tengkuk, diam. Kita pilih "batu".
- Harvard kata boleh sebut "no" atau "go home" dengan suara tegas; Pet Professional Guild kata senyap. Kita pilih senyap.

## Jangan sebut
- "Confirm selamat". Guna "selalunya". Nasihat ini kurang diuji untuk sekumpulan anjing liar yang sudah menyerang.
- Pukul, tendang atau racun anjing. Baka tertentu "jahat". Kes mangsa sebenar dengan nama.
- Babak pandangan anjing, orang jadi pokok, saiz virus dan titik merah pada saraf ialah ilustrasi. Bentuk virus rabies memang macam peluru.
- Nombor kes gigitan dan kelajuan (km/j) tak dipakai dalam draf 2.
