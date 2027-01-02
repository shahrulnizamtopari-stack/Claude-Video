# Panduan Style Video

Rujukan ringkas untuk semua style video dalam repo ni. Tak perlu hafal nama versi: dalam chat baru, sebut je
nama video contoh (contohnya *"macam video lebah"*) dan Claude akan faham.

---

## ⭐ v4 Sinematik (paling gempak)

| Lebah | Gunung berapi |
|---|---|
| ![Lebah](docs/styles/v4-lebah.jpg) | ![Gunung berapi](docs/styles/v4-gunung.jpg) |

**Rupa:** latar gelap, satu warna dominan (emas, merah-oren), objek berkilat dan bercahaya, bloom, vignette,
partikel terapung, kamera macro dekat.

**Sesuai untuk:** benda yang **cantik secara visual**: alam semula jadi, haiwan, angkasa, api, badan manusia, makanan.

**Contoh projek:** `lebah-video/`, `gunung-video/`

**Cara minta:**
> "Buat video [topik] guna style **v4 sinematik**."
> "Visual macam video **lebah**."

---

## v3 Teknikal (bersih dan jelas)

| Periuk nasi | Microwave | Versi malam (bulan) |
|---|---|---|
| ![Periuk nasi](docs/styles/v3-periuk-nasi.jpg) | ![Microwave](docs/styles/v3-microwave.jpg) | ![Bulan](docs/styles/v3-malam-bulan.jpg) |

**Rupa:** latar putih kebiruan, garis hitam halus macam lukisan teknikal, keratan rentas (cutaway), HUD nombor
live, label penunjuk. Ada **versi malam** (latar biru gelap) untuk topik waktu malam.

**Sesuai untuk:** benda **mekanikal** atau cara sesuatu berfungsi: periuk, aircond, microwave, enjin, kunci, alat rumah.

**Contoh projek:** `ricecooker-video/`, `microwave-video/`, `aircond-video/`, `pressure-video/`,
`langit-video/`, `bulan-video/` (versi malam)

**Cara minta:**
> "Buat video [topik] guna style **v3 teknikal**."
> "Visual macam video **periuk nasi**."

---

## 🌏 Map Animation / PETA (geopolitik, isu semasa)

![Laut China Selatan](docs/styles/peta-laut-china-selatan.jpg)

**Rupa:** glob satelit 3D yang gelap, kamera terbang dan zoom masuk/keluar ikut kata kunci. Negara diisi bendera atau
merah (pihak lawan), pin bendera pop bila nama disebut, garis putus menyala. Kad berita dengan tajuk asal dan highlight
pink, nombor merah besar yang count-up, B-roll AI dalam tetingkap kecil atas peta. Caption atas skrin. Outro Follow + Subscribe.

**Sesuai untuk:** konflik, sempadan, laluan dagang, negara lawan negara, berita dunia dengan sudut Malaysia.

**Contoh projek:** `lcs-video/` ("Laut Yang Direbut")

**Cara minta:**
> "Buat video [topik] guna style **map animation**."
> "Macam video **Laut China Selatan** tu."

---

## 🗺️ PETA SEJARAH (peta relief, kisah sejarah)

**Rupa:** peta relief tropika 3D (bukit, laut biru firus ke biru gelap, awan), kamera tak pernah berhenti, punch-zoom
bila sebut kata kunci. Negara dalam cerita warna emas bercahaya, pihak yang ambil warna merah, British warna krim.
Prop 3D three.js (Sultan, James Brooke, kapal, perjanjian, telaga minyak). Tipografi gaya dokumentari, tahun serif
dengan garis emas, sari kata Inter dengan perkataan semasa warna emas pucat. Masa lalu ada tona hangat sikit.

**Sesuai untuk:** sejarah sempadan dan wilayah, perjanjian lama, "macam mana negara ni jadi macam ni".

**Contoh:** episod Brunei ("Brunei pernah hilang 97% tanah dia"), dalam skill `map-shorts-malay`.

**Cara minta:**
> "Buat video [kisah sejarah] guna style **peta sejarah**."
> "Macam video **Brunei 97%** tu."

---

## 🔴🔵 Merah Biru Explainer (isu semasa, bantuan kerajaan, "duit")

| Baki bertimbun | Jawapan rasmi |
|---|---|
| ![Merah Biru: bertimbun](docs/styles/merah-biru-sara-bertimbun.jpg) | ![Merah Biru: luput](docs/styles/merah-biru-sara-luput.jpg) |

**Rupa:** skrin hitam dengan cahaya biru di atas dan grid halus. Warna **biru, merah, hitam, putih sahaja**. Label kecil
berjarak luas, pill biru/merah/putih, kad kaca, kad komen netizen, satu nombor besar yang mengira dalam setiap babak,
pill merah kekal di atas kanan (contoh "19 HARI LAGI"). Kapsyen satu baris di tengah bawah, perkataan jadi putih ikut suara.
Ending ajak share (contoh "SHARE KAT FAMILY"), bukan undian.

**Sesuai untuk:** isu semasa yang dekat dengan poket rakyat: bantuan kerajaan, harga, cukai, tarikh akhir, politik tempatan.
Asal dari video **PRU16 Jaga Negara**, versi tambah baik: video **SARA**.

**Contoh projek:** `sara-video/` ("SARA Bulanan Hangus 31.12")

**Cara minta:**
> "Buat video [topik] guna style **merah biru**."
> "Macam video **SARA** / **PRU16** tu."

---

## 📰 Kad Berita (politik, kenyataan media, isu panas)

| Tarikh akhir | Dua tarikh bertembung |
|---|---|
| ![Kad Berita: tarikh](docs/styles/kad-berita-mkt-tarikh.jpg) | ![Kad Berita: bertembung](docs/styles/kad-berita-mkt-bertembung.jpg) |

**Rupa:** gambar sebenar penuh skrin yang pudar ke hitam. Tag merah, lepas tu tajuk gergasi dua baris (putih, kemudian kuning) yang
bertukar setiap babak. Nama page, tarikh dan bar kemajuan di atas. Transisi sapuan merah-putih. Setiap babak ada satu prop 3D
yang "lakonkan" ayat: kalendar terkoyak, jam, surat kenyataan sebenar dengan highlight, cop, titik kerusi, surat koyak dua.
Kapsyen menyala ikut suara, kredit foto di bawah, dan ending **KOMEN A ATAU B**.

**Sesuai untuk:** berita politik dan isu semasa yang ada kenyataan media, tarikh, orang dan dua pihak bertembung.

**Varian bilik 3D:** bila cerita berlaku di tempat yang tak ada gambar (mesyuarat tertutup), kad bertukar jadi set 3D: pintu bilik,
kerusi kosong dengan tag nama, skrin mesyuarat atas talian, meja yang retak dua, dewan perwakilan angkat kad.

![Kad Berita: kerusi kosong 3D](docs/styles/kad-berita-bilik-kerusi.jpg)

**Varian peta + rakaman sebenar:** glob menjunam ke bandar 3D yang dibina daripada bangunan sebenar, diselang rakaman dan foto tokoh.

| Peta jarak | Rakaman sebenar |
|---|---|
| ![Kad Berita: peta](docs/styles/kad-berita-rumah-peta.jpg) | ![Kad Berita: rakaman](docs/styles/kad-berita-rumah-rakaman.jpg) |

**Contoh projek:** `mkt-umno-video/` ("Dua Tarikh Bertembung"), `bilik-mkt-video/` ("Apa Jadi Dalam Bilik?", ada bilik 3D) dan `rumah-pm-video/` ("PM Baharu Israel Duduk Hotel", peta + rakaman)

**Cara minta:** hantar voiceover dan gambar kenyataan media atau berita, lepas tu:
> "Buat video ni guna style **kad berita**."
> "Macam video **MKT UMNO** tu."
> "Macam video **bilik MKT**, ada bilik 3D."
> "Macam video **rumah PM**, ada peta dan rakaman sebenar."

---

## 🌙 UGC style 1 (video affiliate / UGC, gelap dan premium)

![UGC style 1: Careleaf gelap](docs/styles/ugc1-careleaf-gelap.jpg)

**Rupa:** talking head + B-roll dalam bilik malap. Gradient hitam dari bawah, grade gelap, warna merah kekal kaya.
Kapsyen dua tingkat: baris kecil putih + frasa utama **kuning**, keluar ikut suara. Grafik minimum: spotlight dan
highlight nipis pada kotak masa nama produk disebut, kad **kaca gelap** untuk checklist (di tengah) dan CTA beg kuning.

**Sesuai untuk:** video **TikTok affiliate** yang nak rasa premium dan tenang. Datang sekali dengan skrip tiruan dan
prompt Google Flow 4 × 10 saat.

**Contoh projek:** `careleaf-beetroot/`, `careleaf-beetroot-2/`

**Cara minta:**
> "Edit footage ni guna **UGC style 1**."

---

## 🔥 UGC style 2: PUNCH (video affiliate / UGC yang "power")

![PUNCH: Careleaf](docs/styles/punch-careleaf.jpg)

**Rupa:** talking head + B-roll. Kapsyen italic tebal huruf besar, keluar satu perkataan satu masa ikut suara.
Perkataan penting **hijau lime bercahaya**, perkataan "masalah" **merah**. Babak masalah jadi **hitam putih** lalu
flash cahaya oren balik ke warna. Jubin nombor lime (2 = 5, 1-2-3 jadi PEACH / ZERO SUGAR / HALAL), kad putih
bertindan, timer bulat, produk dalam kad atas latar putih-lime, zoom punch-in hampir setiap ayat, butang beg kuning di hujung.

**Sesuai untuk:** video **TikTok affiliate** dengan footage orang bercakap (UGC / AI-UGC) yang nak rasa laju dan bertenaga.
Versi lebih tenang: **UGC style 1** (`careleaf-beetroot/`) atau style "clean" (`kitsui-fiber/`).

**Contoh projek:** `careleaf-gummies/`

**Cara minta:**
> "Edit footage ni guna **UGC style 2**."
> "Edit footage ni guna style **PUNCH**."

---

## 🏗️ Macam Mana Dibina (bangunan, jambatan, mercu tanda)

| Tajuk besar | Menara naik |
|---|---|
| ![Dibina: tajuk](docs/styles/dibina-jambatan-tajuk.jpg) | ![Dibina: menara](docs/styles/dibina-jambatan-menara.jpg) |

| Bawah tasik (Kenyir) | Askar selamatkan gajah (Kenyir) |
|---|---|
| ![Dibina: Kenyir tajuk](docs/styles/dibina-kenyir-tajuk.jpg) | ![Dibina: Kenyir rakit](docs/styles/dibina-kenyir-rakit.jpg) |

| Tajuk (Bukit Besi) | Orang kampung naik percuma (Bukit Besi) |
|---|---|
| ![Dibina: Bukit Besi tajuk](docs/styles/dibina-bukitbesi-tajuk.jpg) | ![Dibina: Bukit Besi kampung](docs/styles/dibina-bukitbesi-kampung.jpg) |

| Bumbung runtuh (Stadium) | Perlawanan malam (Stadium) |
|---|---|
| ![Dibina: Stadium runtuh](docs/styles/dibina-stadium-runtuh.jpg) | ![Dibina: Stadium malam](docs/styles/dibina-stadium-malam.jpg) |

| Mesin gergasi (Terowong) | Kamera haba 55 °C (Terowong) |
|---|---|
| ![Dibina: Terowong mesin](docs/styles/dibina-terowong-mesin.jpg) | ![Dibina: Terowong panas](docs/styles/dibina-terowong-panas.jpg) |

| Kerusi usung (Bukit Bendera) | Dua gerabak berselisih (Bukit Bendera) |
|---|---|
| ![Dibina: Bukit Bendera usung](docs/styles/dibina-bukitbendera-usung.jpg) | ![Dibina: Bukit Bendera selisih](docs/styles/dibina-bukitbendera-selisih.jpg) |

| Tajuk (Putrajaya) | Jem KL (Putrajaya) |
|---|---|
| ![Dibina: Putrajaya tajuk](docs/styles/dibina-putrajaya-tajuk.jpg) | ![Dibina: Putrajaya jem](docs/styles/dibina-putrajaya-jem.jpg) |

| Tajuk (Jambatan Monorel) | Hari pembukaan (Jambatan Monorel) |
|---|---|
| ![Dibina: Monorel tajuk](docs/styles/dibina-monorel-tajuk.jpg) | ![Dibina: Monorel buka](docs/styles/dibina-monorel-buka.jpg) |

| Tajuk (Kuala Kubu) | Empangan pecah (Kuala Kubu) |
|---|---|
| ![Dibina: Kuala Kubu tajuk](docs/styles/dibina-kualakubu-tajuk.jpg) | ![Dibina: Kuala Kubu pecah](docs/styles/dibina-kualakubu-pecah.jpg) |

| Tajuk (Landasan) | Angkut rel (Landasan) |
|---|---|
| ![Dibina: Landasan tajuk](docs/styles/dibina-landasan-tajuk.jpg) | ![Dibina: Landasan muat](docs/styles/dibina-landasan-muat.jpg) |

**Rupa:** tapak sebenar dibina semula dalam 3D, berjerebu dan nampak macam filem. Satu kamera tanpa potong. Tajuk putih gergasi pecah
bila masa berundur, lepas tu bangunan naik satu-satu ikut tahun, dengan nombor besar dan sumber.

**Sesuai untuk:** macam mana KLCC, masjid, empangan, stadium atau jambatan dibina.

**Contoh projek:** `jambatan-video/` (Jambatan Angkat Kuala Terengganu, bandar) `kenyir-video/` (Empangan Kenyir: bukit, hutan, tasik
dari data ketinggian sebenar) `bukitbesi-video/` (kereta api Bukit Besi: orang, landasan, terowong)
dan `stadium-video/` (bumbung Stadium Gong Badak runtuh: runtuhan, siasatan, perlawanan malam)
dan `terowong-video/` (terowong air bawah Titiwangsa: mesin korek, air memancut, gunung dibelah)
dan `bukitbendera-video/` (kereta api Bukit Bendera: bukit dan bandar dari data peta, model cara kerja atas meja)
dan `putrajaya-video/` (bandar Putrajaya: tasik, kementerian, jem KL, "kalau tak pernah dibina")
dan `monorel-video/` (jambatan monorel Putrajaya: projek terbiar, 20 tahun dalam enam saat, dibaiki dan dibuka semula)
dan `kualakubu-video/` (Ampang Pecah: empangan pecah, banjir simulasi, pekan yang hilang, satu jalan empat zaman)
dan `landasan-video/` (landasan Pantai Timur: peta timbul, kereta api wap, tebing batu kapur, jambatan diletup, zaman perang)

**Tanda page:** nama "Tahu Dok?" kecik bawah tajuk, lepas tu tanda pudar yang berpindah tempat setiap lebih kurang 8 saat, supaya orang susah nak
guna balik video.

**Cara minta:**
> "Buat video [bangunan] guna **style dibina**." Hantar sekali gambar bangunan dari semua sudut.

---

## 🧊 Library 3D (73 style siap)

| Duit dan skala | Siasatan dan kemalangan |
|---|---|
| ![Duit dan skala](.claude/skills/3d-styles/references/previews/group3.jpg) | ![Siasatan](.claude/skills/3d-styles/references/previews/group4.jpg) |

**Rupa:** macam-macam. 73 style 3D daripada repo luar (lesen MIT), setiap satu ada demo.

**Sesuai untuk:** benda yang style kita belum ada: banding saiz atau duit, bilik kejadian 3D, replay kemalangan,
badan manusia, angkasa, belah kilang atau kabel.

**Senarai penuh:** `.claude/skills/3d-styles/references/catalogue.md`

**Cara minta:**
> "Buat video [topik] guna **3d-styles wealth-scale-skyscraper**."
> "Tunjuk style 3D yang sesuai untuk [topik]."

---

## TAPI… JADI: kenapa benda direka macam tu

| Belah rumah | Hujung cerita |
|---|---|
| ![Belah](docs/styles/tapi-jadi-belah.jpg) | ![Malam](docs/styles/tapi-jadi-malam.jpg) |
| ![Hutan, asap](docs/styles/tapi-jadi-hutan-asap.jpg) | ![Hutan, api](docs/styles/tapi-jadi-hutan-api.jpg) |
| ![Perigi, dinding runtuh](docs/styles/tapi-jadi-perigi-runtuh.jpg) | ![Perigi, paras air](docs/styles/tapi-jadi-perigi-perigi.jpg) |

**Rupa:** 3D separa realistik, hujan, biru sejuk di luar dan oren hangat di dalam. Rumah dibelah untuk tunjuk air, angin dan haba bergerak.

**Cerita:** "Kalau kau… Tapi… Jadi kau…". Setiap penyelesaian bawa masalah baru. Kapsyen 1-3 patah perkataan, satu perkataan kuning. Tiada muzik.

**Sebut:** *"style tapi jadi"* *"macam video rumah tiang"* atau *"macam video hutan"* atau *"macam video perigi"*. **Contoh projek:** `rumah-tiang-video/`, `hutan-video/`, `perigi-video/` (perigi kampung: tanah berlapis, cincin batu, paras air naik turun)

---

## Style lama (masih boleh guna)

| v2: Lif | v1: Kapal terbang |
|---|---|
| ![Lif](docs/styles/v2-lif.jpg) | ![Kapal terbang](docs/styles/v1-kapal-terbang.jpg) |

**Rupa:** pulau terapung low-poly waktu senja, warna kartun yang hangat. Kapsyen satu perkataan besar.

**Contoh projek:** `lift-video/` (v2), `plane-video/` (v1)

---

## Kalau tak pasti nak pilih yang mana

Cakap je topik dan *"buat visual gempak"*. Claude akan pilih sendiri:
- Topik **mekanikal** → v3 teknikal
- Topik **cantik secara visual** → v4 sinematik

---

## Tetapan yang dah jadi standard

- **Format:** 1080×1920 (9:16), 30fps.
- **Durasi:** ikut panjang voiceover kau (suara tak dipercepatkan atau dilambatkan).
- **Kapsyen:** 2–3 patah perkataan, perkataan yang sedang disebut berlatar biru. Kedudukan dah **dinaikkan**
  (bukan terlalu bawah), ikut permintaan masa video langit.
- **Nombor dalam kapsyen:** voiceover sebut dalam perkataan ("seribu dua ratus darjah"), kapsyen tunjuk angka (1200°C).
- **Video loop:** frame terakhir sama dengan frame pertama.

## Proses biasa

1. Beritahu topik, Claude tulis **skrip viral** (hook, isi, penutup) dan versi satu perenggan.
2. Kau rakam **voiceover** (ElevenLabs) dan hantar fail MP3.
3. Claude ukur durasi, sync kapsyen dan animasi, dan render final (30–50 minit).
4. Kalau nak, minta **storyboard** atau **preview** dulu sebelum render final. Kalau tak, cakap *"terus final render"*.

## Tip jimat kuota

**Satu video, satu chat baru.** Semua style dan proses dah disimpan dalam repo, jadi chat baru terus tahu cara kerja.
Untuk ubah sikit video yang baru siap, teruskan dalam chat yang sama.
