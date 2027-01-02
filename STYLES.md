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

## 🚁 DRON 3D (kenapa benda ni dibina macam tu)

| Hook | Punca (merah) | Jawapan (oren) |
|---|---|---|
| ![DRON 3D: hook](docs/styles/dron3d-hook.jpg) | ![DRON 3D: punca](docs/styles/dron3d-punca.jpg) | ![DRON 3D: jawapan](docs/styles/dron3d-jawapan.jpg) |

**Rupa:** model seni bina yang halus dan terperinci dengan cahaya filem: matahari petang, latar kabur lensa, bumbung genting,
rumah kedai lama, rumput dan pokok sebenar, sungai yang memantul. Satu kamera dron yang **tak pernah cut**. Tanah boleh dibelah
untuk tunjuk lapisan bawah. Benda dibina, tenggelam atau condong depan mata. Punca masalah kilat **merah**, jawapan kilat **oren**.
Label kecil untuk 2-3 bahagian penting, dan kapsyen kecil warna
lembut (putih hangat atas pil gelap lutsinar, perkataan semasa warna pasir).

**Sesuai untuk:** "kenapa" tentang struktur dan tempat: jambatan, menara, empangan, terowong, terusan, pulau, pantai.
Tak sesuai untuk politik, duit atau cerita orang.

**Contoh:** demo "Menara Condong Teluk Intan" (25 saat) dalam skill `dron-3d`.

**Versi paling real:** batu, tanah, pokok dan langit daripada gambar sebenar, plus kabus dan rupa bumi sebenar. Contoh: `terowong-video/`
(Terowong ECRL Genting). Sebut **"maximum realism"** kalau nak yang ni.

![DRON 3D real: terowong](docs/styles/dron3d-real.jpg)

**Versi laut:** ombak, pantulan dan silau matahari macam gambar kamera, dasar laut boleh dibelah. Contoh: `jambatan-video/`
(Jambatan Kedua Pulau Pinang).

![DRON 3D laut: jambatan](docs/styles/dron3d-laut.jpg)

**Versi hutan dan tapak bina:** pokok sebenar (kulit kayu dan daun dari gambar), bandar yang boleh mengecil balik ke zaman dulu, lubang asas dengan
jengkaut, tiang dan lori simen, siang ke malam. Contoh: `pokok-video/` (RM430 ribu untuk sebatang pokok).

![DRON 3D hutan: pokok Menara KL](docs/styles/dron3d-hutan.jpg)

**Versi banjir dan tasik:** hujan lebat, air banjir yang naik turun, alur limpah, empangan yang terhakis dan pecah, kampung dan sawah.
Contoh: `empangan-video/` (Tengah banjir, empangan lepas air lagi?).

![DRON 3D banjir: empangan](docs/styles/dron3d-banjir.jpg)

**Versi sejarah:** lompat dari zaman sekarang ke 1909 dan balik, kapal wap, tongkang, feri gerabak, keretapi, jambatan angkat, letupan dan asap.
Contoh: `tambak-video/` (Tambak Johor ni, dulu boleh dibuka).

![DRON 3D sejarah: Tambak Johor](docs/styles/dron3d-sejarah.jpg)

**Versi bawah laut:** laut dibelah macam akuarium sambil benda terapung dan tenggelam, parit dikorek, kilang tepi pantai, bot tunda, batu ditimbus.
Contoh: `dasarlaut-video/` (Terowong bawah laut ni, tak dikorek), siap dengan storyboard bergambar (`storyboard-1.jpg`, `storyboard-2.jpg`).

![DRON 3D bawah laut: terowong](docs/styles/dron3d-bawahlaut.jpg)

**Versi belahan sisi (rancak), pilihan utama sekarang:** dunia dibelah memanjang dan ditengok dari tepi macam akuarium: langit, laut teal, terowong terang dengan kereta merah,
tanah berlapis warna. Kamera dekat dan meluru dari babak ke babak (kabur gerakan, tanpa potongan), nombor besar, sari kata tebal 2 hingga 4 perkataan.
Contoh: `dasarlaut2-video/`. Sebut "DRON 3D belahan sisi" atau "macam terowong versi 2".

**Dalam bangunan, ada orang dan perabot sebenar:** `kondo-video/`. Sama gaya belahan sisi, tapi masuk dalam rumah: sofa, katil, dapur dan orang yang nampak betul, air mengalir dalam paip yang dibelah. Sebut "macam video kondo".

![DRON 3D dalam bangunan: kondo](docs/styles/dron3d-kondo.jpg)

**Api, asap, lif dan tangga:** `api-video/`. Kondo yang sama, tapi ada lubang lif, tangga dan pintu api. Asap nampak berisi, orang boleh hilang dalam asap. Sebut "macam video api kondo".

![DRON 3D kebakaran: kondo](docs/styles/dron3d-api.jpg)

**Malam, seram dan siasatan:** `guli-video/`. Rumah gelap pukul 3 pagi, lampu sorot pada suspek, siling dibelah untuk tunjuk punca sebenar, twist di hujung. Sebut "macam video bunyi guli".

![DRON 3D malam dan siasatan: guli](docs/styles/dron3d-guli.jpg)

**Kamera ikut benda laju:** `kabel-lif-video/`. Lif jatuh dan meluncur naik, kamera melekat pada lif sementara tingkat berlari di belakang, nombor tingkat mengira, mesin dibuka untuk tunjuk brek. Sebut "macam video kabel lif".

![DRON 3D lif jatuh: kabel lif](docs/styles/dron3d-lif.jpg)

![DRON 3D belahan sisi: terowong](docs/styles/dron3d-belahan.jpg)

**Cara minta:**
> "Buat video [topik] guna style **DRON 3D**."
> "Macam video **menara condong** tu."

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
