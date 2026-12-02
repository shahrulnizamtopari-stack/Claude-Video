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
Versi sinematik dengan tipografi stylish: **UGC style 3** (`ugc3-careleaf/`).

**Contoh projek:** `careleaf-gummies/`

**Cara minta:**
> "Edit footage ni guna **UGC style 2**."
> "Edit footage ni guna style **PUNCH**."

---

## 🎬 UGC style 3: spotlight (video affiliate / UGC, gelap + tipografi bergerak)

![UGC style 3: Careleaf spotlight](docs/styles/ugc3-careleaf-spotlight.jpg)

**Rupa:** talking head gelap bawah **satu lampu spotlight** dari atas, B-roll pun digelapkan supaya satu dunia.
Teks tiga tingkat ikut suara: baris kecil sans nipis, perkataan **tulisan tangan kuning lemon** (Great Vibes) sebaris
dengan perkataan biasa, dan satu **perkataan gergasi** putih-kelabu dengan titik kuning. Perkataan gergasi boleh
**bertukar** atas beat ("5 minit" → "semput.", "kurang" → "lancar."). Kad **kaca "ID badge"** bingkai orang tu, kemudian
mengecil jadi ikon tick masa nama produk. Dua **kad hitam** re-hook (grid titik, bulatan berputar), pil kaca
(Zero sugar / Halal), jubin 1 2 3, tanda tambah kuning berputar, kursor klik, potongan blur-ke-tajam.
Bunyi: bed gelap perlahan yang senyap dalam kad hitam, dentuman besar hanya pada 6 perkataan utama.

**Sesuai untuk:** video **TikTok affiliate** yang nak rasa "editor pro", sinematik dan stylish, tak sebising PUNCH.

**Contoh projek:** `ugc3-careleaf/`

**Cara minta:**
> "Edit footage ni guna **UGC style 3**."
> "Edit footage ni guna style **spotlight**."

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
