# Analisis 4 video Islamik rujukan (frame by frame)

Dikaji: 13 Dis 2026. Semua 576×1024, 30 fps, suara latar Bahasa Inggeris, tiada potongan kamera keras (satu "set" per video).
Frame diekstrak 1 fps (contact sheet) + 10 fps pada detik penting untuk tengok easing.

| # | Akaun | Durasi | Rupa | Format |
|---|---|---|---|---|
| 1 | @nurhabits | 50 s | Vektor 2D rata, masjid malam, tanglung tergantung, lelaki solat atas sejadah | Satu hadis qudsi (Al-Fatihah = perbualan) |
| 2 | @verse.sakinah | 2 min 41 s | Kartun garisan tebal atas kertas krim berbingkai, corak bintang Islamik samar | Tafsir satu surah (Al-'Adiyat) melalui metafora kuda |
| 3 | @tanzil_quran | 64 s | Pandangan atas meja makan, flat vector, merah marun + teal | Senarai "5 adab makan" dengan hadis |
| 4 | @tanzil_quran | 32 s | 3D low-poly, saf jemaah dari belakang, gelombang cahaya | Satu hadis (Amin bersama malaikat) |

## Apa yang semua 4 buat (inilah formula yang monetise)

1. **Tiada muka / muka minimum.** Watak dilihat dari belakang, atas, atau muka tanpa ciri. Selamat dari segi hukum
   gambaran, dan penonton dari semua mazhab selesa share.
2. **Teks Arab sebagai "hero".** Ayat/hadis muncul dalam tulisan Arab sebenar (emas atau dakwat gelap), satu perkataan
   dibulatkan atau diwarnakan bila disebut. Ini yang bagi rasa "ilmu", bukan sekadar motivasi.
3. **Sumber sentiasa di skrin.** "SAHIH MUSLIM 2019", "Al-Adiyat · 100:6", "SAHIH AL-BUKHARI 780". Kepercayaan = share.
4. **Satu set, satu cerita.** Tiada montaj stok. Kamera tolak masuk / keluar dalam dunia yang sama.
5. **Satu idea per ayat suara.** Setiap ayat VO ada satu perubahan visual (cahaya, kad, ikon, label).
6. **Penutup yang ada tindakan.** "Malam ni, kira 3 nikmat", "Send this to someone who needs it", "Read it again. Slowly."
   Ini pemacu *share* dan *save*, dua isyarat paling kuat untuk algoritma.

## Teknik spesifik yang berbaloi dicuri (dan diubah)

- **#1 Cahaya ikut makna:** masjid biru sejuk bila hamba bercakap; bertukar keemasan bila "Allah menjawab".
  Caption atas dengan *selection box* biru pada kata yang disebut; kata kunci besar emas (ANSWERS, PRAISED ME).
- **#2 Kad "ARABIC KEY":** satu perkataan Arab diurai: tulisan, sebutan (merah, italik), maksud. Ini momen "aha" yang
  orang screenshot. Caption dalam kotak kertas, perkataan belum disebut kelabu pudar (mata baca ke depan, telinga ikut).
  Metafora berlapis (kuda bagi semua walaupun diberi sedikit → manusia diberi banyak tapi kufur). Panjang 2:41 tapi tak
  bosan sebab setiap 3-5 s ada benda baru.
- **#3 Progress dots 1-2-3-4-5-+** di atas, label hadis di bawahnya, pil kata kunci berwarna (hijau = buat, merah =
  jangan, ungu = syaitan, kuning = penting). Format senarai = penonton tunggu sampai habis.
- **#4 Gelombang suara** sebagai metafora visual (Amin serentak = garis cahaya bercantum).

## Kelemahan yang kita elak

- #1 dan #3 rupa "template Fiverr": vektor rata generik, boleh sesiapa tiru.
- #4 low-poly 3D nampak murah dan muka kosong menakutkan sikit.
- Semua dalam Bahasa Inggeris. Pasaran Melayu untuk format ini masih **kosong** di tahap kualiti ini.
- Tiada identiti jenama yang kuat. Tukar watermark, dah tak tahu siapa punya.

## Keputusan: style LENTERA

Gabung kekuatan #1 (cahaya = makna) + #2 (kad kata kunci, metafora, penutup amalan) + #3 (progress + sumber), tapi
dalam rupa yang **tak boleh ditiru dengan template**: diorama kertas potong 3D sebenar (Three.js), lapisan kertas dengan
bayang lembut, diterangi pelita. Lihat `.claude/skills/lentera-style/SKILL.md`.
