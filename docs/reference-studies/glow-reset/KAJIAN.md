# Kajian rujukan: "Glow Reset" (iklan serum gaya editorial vintaj)

Sumber: video showcase 720×1280, 39.7 s, 30 fps. Iklan sebenar duduk dalam "phone card" (crop `388:690:278:276`).
Bingkai ungu, label "Opus 5.5", kad "Before / voice" dan logo "Tahreem Visuals" ialah pembalut showcase pencipta itu.
**Jangan tiru pembalut tu**, yang kita nak ialah iklan dalam kad.

Papan keyframe: `keyframes.jpg` (22 frame berlabel).

---

## 1. Ringkasan gaya (satu ayat)

Iklan motion-graphic "majalah vintaj": latar crimson gelap bervignet, semua gambar orang dan produk generik jadi
**halftone hitam-putih/sepia**, produk hero kekal **emas berwarna**, teks serif tebal krim besar muncul **tepat pada
perkataan voiceover**, aksen merah jambu (garis titik, coretan), buih emas, dan peralihan "fizikal" (kain satin, dakwat, glitch).

## 2. Nombor penting

| Perkara | Nilai |
|---|---|
| Panjang | 39.7 s, 16 babak, purata **~2.4 s/babak** |
| Perkataan besar baru | setiap **~0.5-0.8 s** (ikut VO) |
| VO | 106 perkataan / 38 s ≈ **2.8 pkt/s**, BI, suara tenang hangat (pic median ~175 Hz) |
| Kamera | setiap babak ada **push-in perlahan** (scale 1.00 → ~1.06) + parallax sikit; tiada babak statik |
| Peralihan | semuanya jatuh dalam **jeda nafas** VO (0.2-0.4 s) |

### Palet (diambil dari frame)

| Peranan | Hex |
|---|---|
| Tengah latar (radial) | `#a3353f` |
| Tepi latar | `#450f1a` |
| Sudut / bawah (hampir hitam) | `#11070b` |
| Teks krim | `#f1e4d0` (highlight `#ffe5e6`) |
| Aksen merah jambu (coretan, bulatan titik) | `#ec3b67` |
| Produk emas / minyak | `#7a5733` → `#c8924a` (sorotan) |
| Beam spotlight | krim-oren lut sinar ~20% atas crimson |

### Tipografi

- **Tajuk besar:** serif kontras tinggi, tebal, sempit, HURUF BESAR (rupa macam Playfair Display Black / Abril Fatface
  dimampatkan ~85%). Saiz ikut lebar: 1-2 perkataan memenuhi ~90% lebar.
- **Baris kecil:** serif sama, tebal, huruf besar, 1/5 saiz tajuk ("TIRED OF DEALING WITH", "POWERED BY").
- **Label kecil jarak luas:** "F O R M U L A", "NIACINAMIDE · SERUM" (letter-spacing ~0.4em).
- **Satu-satunya italik:** "refreshed." pada kad penutup, serif italik. Simpan italik untuk ayat terakhir.

### Tekstur yang sentiasa ada
- **Halftone** (titik bulat ~4 px pada 1080) atas semua foto + produk generik; produk hero pun ada halftone halus.
- **Film grain** + debu/zarah kecil terapung.
- **Penanda segitiga putih kecil** di tepi kiri/kanan (macam registration mark cetakan), bergerak sikit.
- **Vignet** berat; teks bawah sentiasa atas kawasan gelap.

## 3. Pergerakan teks (perbendaharaan)

1. **Blur-in:** opacity 0 + blur ~12 px + scale 1.08 → tajam dalam ~0.2 s. Keluar: sebaliknya (blur-out 0.2 s).
   Ini gerakan utama untuk SEMUA perkataan besar.
2. **Typewriter:** baris kecil ditaip huruf demi huruf (~30 huruf/s) ikut VO.
3. **Tukar perkataan di tempat sama:** UNEVEN → OILY → DULL (crossfade blur 0.15 s, saling bertindih).
4. **Huruf jatuh berselerak lalu tersusun:** "LIGHTWEIGHT" (huruf berputar/jatuh dari atas, mendarap 0.4 s).
5. **Coretan merah jambu (strike-through):** garis dilukis kiri→kanan 0.15 s; senarai STEP 1-5 dicoret satu-satu
   (beza 0.1 s). Dipakai juga atas "UN" (UNEVEN → EVEN TONE) dan "MORE".
6. **Kaunter nombor:** 0.3% → 5.0% → snap jadi "5%" (count-up ~0.6 s dengan blur gerak).
7. **Anotasi lukisan tangan putih:** bulatan oval keliling produk, anak panah melengkung ke "THE RIGHT ONES",
   tanda X atas produk generik (stroke-draw 0.3 s).

## 4. Senarai babak (masa = video asal)

| # | Masa | VO | Visual | Gerak / peralihan keluar |
|---|---|---|---|---|
| 1 | 0.0-1.7 | "Your skin deserves more than just" | Muka wanita halftone (potongan kepala) atas crimson. YOUR / SKIN besar bawah. DESERVES, MORE, THAN, JUST kecil bertabur keliling kepala, keluar satu-satu ikut VO | push-in |
| 1b | 1.7-3.1 | "another skincare product." | Perkataan kecil blur-out; botol generik halftone masuk dari tepi dengan motion blur + garis lakaran bulat. ANOTHER SKINCARE + **PRODUCT.** | → **lipatan kain satin merah** dari bawah kanan (3.1-3.4) |
| 2 | 3.4-7.6 | "Tired of dealing with uneven skin tone, excess oil, and dull looking skin?" | Close-up melampau muka (mata/pipi/hidung) halftone sepia. Tajuk taip. Perkataan besar bertukar UNEVEN→OILY→DULL; senarai kecil terbina bawah tajuk; **bulatan titik merah jambu** dilukis atas pipi; garis titik buruj (bintang ✦ mata→hidung); "LOOKING SKIN?" | → **glitch** (warna teal, jalur imbasan merah jambu+hijau mint, 0.3 s) |
| 3 | 7.9-10.3 | "Meet Glow Reset Niacinamide Serum." | MEET kecil, GLOW, RESET besar atas. **Produk naik dari bawah** ke dalam **beam spotlight**, buih emas naik | → blur-dissolve |
| 4 | 10.4-12.6 | "Powered by 5% Niacinamide," | Kaunter 0.3%→5%, NIACINAMIDE blur-in, buih memecah keluar, cincin titik dilukis | → zoom-through blur |
| 5 | 12.7-14.1 | "this lightweight formula" | **Pipet emas** menyerong dari atas kanan, titisan bercahaya terbentuk & menitis. LIGHTWEIGHT huruf berselerak tersusun, F O R M U L A, buih merah berkilat naik | → crossfade blur |
| 6 | 14.2-16.5 | "helps improve the appearance of uneven skin tone," | Muka close-up kelabu. IMPROVE. **Bar cahaya menegak menyapu kiri→kanan**: kelabu malap → krim cerah (before/after). UNEVEN TONE → coret "UN" → EVEN TONE | → **kain satin** lagi |
| 7 | 16.8-18.2 | "control excess oil," | **Titisan minyak emas** bercahaya tengah, buih mengorbit membesar keluar, cincin titik. CONTROL / EXCESS OIL | → blur-dissolve |
| 8 | 18.3-19.7 | "and strengthen your skin barrier." | Muka kecil tengah, **perisai buih** bergelang-gelang tersusun keliling (metafora barrier). STRENGTHEN YOUR / SKIN BARRIER | → **tompok dakwat** (frame mengecut jadi tompok tak sekata atas hitam, lalu tompok membesar buka babak baru) |
| 9 | 20.0-21.6 | "No complicated routines," | Botol & balang generik halftone **jatuh/berguling masuk dari tepi**, motion blur. **X putih** dilukis atas produk | → blur |
| 10 | 21.7-23.2 | "no unnecessary steps." | STEP 1-5 tersusun, dicoret satu-satu; NO UNNECESSARY + STEPS | → whip vertikal |
| 11 | 23.3-25.6 | "Just a simple addition to your daily skincare routine" | Produk hero naik depan longgok produk generik → longgok surut. JUST A / SIMPLE. **Ikon matahari ☀ dan bulan ☾** + lengkung titik atas botol (pagi/malam). DAILY ROUTINE | → **kain satin** (atas kiri) |
| 12 | 26.0-28.3 | "for healthier looking, smoother, and more balanced skin." | Wanita senyum halftone dalam **vignet bujur bercahaya**, kilauan ✦ berkelip. HEALTHIER / LOOKING, / SMOOTHER / & MORE BALANCED | → **runtuhan botol** mencurah menyerong menutup skrin (28.3-29.3) |
| 13 | 29.3-32.1 | "Because great skin isn't about using more products," | Botol generik **terapung/jatuh** melintasi frame berlapis kedalaman. Tajuk taip, MORE besar + PRODUCTS, **MORE dicoret** | → blur-dissolve |
| 14 | 32.3-33.9 | "it's about choosing the right ones." | Barisan: produk hero tengah antara 4 produk generik (naik dari bawah). IT'S ABOUT / CHOOSING. **Bulatan lukisan tangan** keliling hero + **anak panah** "THE RIGHT ONES" | → blur-dissolve |
| 15 | 34.0-35.9 | "Give your skin the care it deserves." | **Jantung ukiran anatomi vintaj** berwarna merah jambu, berputar/zoom perlahan. GIVE YOUR SKIN THE / CARE / IT DESERVES | → **tompok dakwat** |
| 16 | 36.1-39.7 | "Glow Reset. Your skin refreshed." | **Kad penutup:** GLOW RESET atas, produk naik ke dalam beam spotlight, kilauan, buih emas. YOUR SKIN / *refreshed.* (italik). Footer kecil "NIACINAMIDE 5% · SERUM". Tahan ~2.5 s | tamat |

**Struktur skrip (boleh guna semula untuk mana-mana produk):**
hook "kulit kau layak lebih" → 3 masalah → MEET produk → bahan + nombor → tekstur → 3 manfaat (1 babak setiap satu)
→ "tak perlu rutin rumit" → "cuma satu langkah mudah" → hasil → falsafah ("bukan lebih banyak, tapi yang betul")
→ emosi ("jaga kulit macam ia layak") → kad penutup nama + slogan.

## 5. Bunyi / SFX

Analisis spektrogram + onset, dipadankan dengan visual (aku tak boleh "dengar", jadi ini bacaan dari data):

- **Muzik latar:** satu track berterusan, pad sintetik hangat (tenaga kuat ~0.9-1.9 kHz) + rentak lembut
  **~128 BPM (rasa half-time ~64)** dengan corak kick berganda ("dum-dum", jarak ~0.26 s). Tak naik turun banyak;
  kekal di bawah VO (bunyi keseluruhan stabil sekitar -15 hingga -20 dB RMS).
- **VO:** paling kuat, kering, bersih, tiada reverb. Muzik di-duck sedikit di bawahnya.
- **Whoosh** pada setiap tukar babak (3.1, 7.7, 10.3, 12.6, 14.1, 16.6, 18.2, 19.7, 21.6, 23.2, 25.7, 28.3, 32.1, 33.9, 35.9):
  sapuan nada menurun di jalur 2-5 kHz, ~0.3 s.
- **Impak sub / "boom"** (tompok tenaga rendah 60-250 Hz yang nada turun) pada pendedahan besar:
  MEET GLOW RESET (~7.8-8.0), "5%" (~10.8-11.2), kad penutup (~36.1).
- **Glitch noise** pendek pada 7.6-7.9 (peralihan glitch).
- **Klik/tik halus** pada setiap perkataan besar pop masuk (puncak kecil frekuensi tinggi bertaburan seiring teks).
- **Shimmer / kilauan** (frekuensi tinggi berdesir) pada kilauan ✦ (26.5-28) dan kad penutup (36.3+).
- **Nada loceng/chime** (~1.1 kHz, garis mendatar dalam spektrogram) sekitar 35.6-35.9, sebelum kad penutup.
- **Gemerincing/bunyi jatuh** botol: onset frekuensi tinggi rapat pada 29.4-30.5 (runtuhan botol).
- **Penutup:** muzik fade out ~38.4 → 39.7 (dari -20 dB ke -50 dB).

Fail SFX yang dah ada dalam repo (`careleaf-gummies/assets/audio/`): `whoosh-short.mp3` (tukar babak),
`sfx_impact.wav` (boom pendedahan), `click-soft.mp3` / `pop.mp3` (perkataan pop), `sparkle.mp3` (kilauan),
`ping.mp3` (ganti chime), `sfx_riser.wav` (sebelum kad penutup). Yang belum ada: glitch noise, bunyi kain satin, bunyi botol jatuh.

## 6. Cara tiru untuk produk sebenar (Flow untuk B-roll produk sahaja)

Pembahagian kerja:

| Lapisan | Dibuat dengan |
|---|---|
| Latar crimson, vignet, grain, halftone, penanda segitiga | HyperFrames (CSS/shader) |
| Teks, coretan, bulatan titik, anak panah, ikon ☀☾, kilauan, buih | HyperFrames (SVG + GSAP) |
| Peralihan kain satin, tompok dakwat, glitch | HyperFrames (overlay video/shader) |
| **Shot produk sebenar** | **Flow (Veo)** dengan foto produk sebenar sebagai ingredient / frame mula |
| Muka orang (hook, masalah, hasil) | Flow juga, atau stok, kemudian di-halftone + B&W dalam HyperFrames |

**Peraturan penting supaya footage Flow "masuk" dalam gaya ni:**
1. Minta Flow latar **crimson gelap rata, seamless, vignet** (`#a3353f` tengah → hampir hitam tepi), tiada prop lain.
   Jadi tepi klip bercantum terus dengan latar grafik kita.
2. **Kamera statik atau push-in perlahan sahaja.** Gerakan rumit kita buat sendiri dalam HyperFrames.
3. Ruang kosong **atas 35%** frame untuk tajuk (produk duduk tengah-bawah).
4. Produk hero **kekal berwarna**; muka orang dan produk "pesaing" kita tukar jadi halftone B&W.
5. Klip 4-8 s, kita potong 1.5-3 s yang terbaik.

**Senarai shot B-roll produk untuk Flow** (padan dengan babak di atas):

| Babak | Shot | Prompt asas (EN, untuk Flow) |
|---|---|---|
| 3 & 16 | Produk naik ke dalam spotlight | "The [product] rises slowly into frame from below and settles centre, a single warm spotlight beam from above, seamless deep crimson background fading to black at the edges, tiny golden dust particles, static camera, studio product shot, 9:16" |
| 5 | Macro tekstur / pipet menitis | "Extreme macro of the [product]'s dropper/applicator, one golden drop slowly forms and falls, deep crimson background, soft rim light, shallow depth of field, static camera, 9:16" |
| 7 | Tekstur cecair/krim | "Macro of a single droplet of [product texture] on a dark crimson glossy surface, light catches it, small bubbles drift up, static, 9:16" |
| 11 | Produk depan longgok produk lain | "The [product] stands in front, a pile of plain unbranded white and black skincare bottles behind it slides away out of frame, deep crimson background, static camera, 9:16" |
| 14 | Barisan produk | "The [product] in the centre of a row of four plain unbranded white bottles and tubes, all rise gently into frame, deep crimson seamless background, top spotlight, static camera, 9:16" |
| 9 & 13 | Produk generik jatuh / terapung | lebih senang buat dalam HyperFrames dari cutout PNG botol generik (motion blur + parallax), tak perlu Flow |

Shot muka (babak 1, 2, 6, 8, 12): "Close-up portrait of a [Malay woman, 20s], neutral expression / natural smile,
plain dark background, soft key light, static camera, 9:16". Kemudian B&W + halftone + krim sepia dalam HyperFrames.

## 7. Langkah seterusnya (bila nak buat)

1. Beri: foto produk sebenar (beberapa sudut), nama, bahan utama + nombor, 3 masalah, 3 manfaat, slogan penutup.
2. Aku tulis skrip BM ikut struktur §4 (≈ 2.5-2.8 pkt/s, 35-40 s) + prompt Flow per shot.
3. Kau jana klip Flow + VO; aku bina dalam HyperFrames dengan gaya ni, papan cerita dulu, kemudian preview, kemudian render.
