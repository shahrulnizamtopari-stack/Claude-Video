# Style "MAP ANIMATION" (PETA): panduan lengkap + video "Askar Israel Seludup Senjata dari Syria"

Fail ni boleh diberi terus pada AI lain (Gemini, ChatGPT dan lain-lain). Ia terangkan **rupa, gerakan, bunyi dan cara kerja**
style ni, dan diikuti skrip + storyboard video semasa.

**Nama style:** MAP ANIMATION (juga dipanggil "style PETA").
**Jenis video:** explainer isu semasa / geopolitik, menegak 1080×1920 (TikTok, Reels, Shorts), voiceover Bahasa Melayu.
**Video rujukan pertama:** "Laut Yang Direbut" (Laut China Selatan).

---

## 1. Rupa (look)

### Peta / glob
- **Glob satelit 3D yang gelap** (imej NASA Blue Marble topo + bathy, laut biru gelap), ruang angkasa hitam di sekeliling (`#05070b`).
- **Tiada lingkaran atmosfera biru** di tepi glob (terlalu tebal, dibuang).
- Untuk zoom dekat: tampal **imej satelit resolusi tinggi** (contoh Sentinel-2 cloudless) atas kawasan cerita, tepi dilembutkan
  (feather) dan warna disamakan dengan glob supaya tiada kotak nampak.
- **Sempadan negara:** garis putih nipis (Natural Earth), kira-kira 35-55% legap.
- **Negara dalam cerita:** diisi **bendera negara itu**, dipotong ikut bentuk negara (legap 40-70%), garis tepi putih.
- **Pihak lawan / ancaman:** isian **merah** (`rgba(190,18,40,.6)`) dengan garis imbasan (scanlines) halus.
- **Vignette:** atas dan bawah gelap (gradient ke `#05070b`), tengah terang.

### Garisan atas peta
- **Garis putus-putus menyala** (merah `#ff2d46` untuk tuntutan / ancaman, kuning `#ffce00` untuk laluan, putih untuk ukuran).
- **Anak panah melengkung** dengan kepala anak panah dan cahaya kabur (glow) di belakang.
- Lebar garis kekal sama di skrin walaupun kamera zoom.
- Garis yang tak tepat (tiada data sumber) **mesti** ada tag **"ANGGARAN"**.

### Pin (label atas peta)
- **Pin bendera:** bendera kecil 56×38 px, bingkai putih 3 px, label nama di bawah.
- **Pin lokasi:** titik putih 26 px (bingkai gelap), label **monospace huruf besar** (JetBrains Mono 700, 20 px, latar `#0b0d12`),
  sub-tag kecil di bawah (putih, atau merah `#ff2d46` untuk perkara buruk).
- **Label kawasan besar:** serif italik lembut (EB Garamond, 40 px, putih 85%), contoh "Syria", "Gunung Hermon".
- **Ping:** bulatan merah berdenyut di lokasi penting.

### Kad (separuh bawah skrin, lebar 760 px)
- **Kad berita:** kepala hitam (titik merah, nama media huruf besar, tarikh mono kelabu), badan putih dengan **tajuk asal dalam serif**
  (EB Garamond 46 px), **highlight pink** (`rgba(255,64,110,.42)`) menyapu frasa penting tepat bila disebut, kaki "Tajuk asal · laman.com".
- **Kad statistik:** latar gelap 94%, kicker mono huruf besar, **nombor gergasi merah italik serif** (EB Garamond 700 italic, 150-200 px)
  yang **count-up**, unit putih Inter 800, bar kemajuan merah nipis.
- **Cop (stamp):** teks merah dalam bingkai merah, condong -8°, contoh "DIDAKWA", "KALI KE-2", "TIADA".
- **Kad petikan:** kepala hitam (siapa + bila), badan putih dengan petikan serif italik + highlight pink, kaki "Terjemahan / sumber".
- **Lencana agensi / ikon:** kotak gelap kecil dengan ikon ringkas + nama, pop satu-satu.
- **Undian ending:** dua kotak besar 400×330 (hijau `#14834d` dan merah `#b3121f`) dengan emoji + teks, "KOMEN ↓" kuning `#ffce00`.

### Tajuk hook
- Tajuk **slam masuk** atas peta pada saat pertama: baris kecil kuning (Inter 800, 54 px, jarak huruf lebar),
  baris besar putih + merah (Inter 800, 110-230 px), garis merah di bawah.

### Caption (sari kata)
- **Jalur bawah** (y ≈ 1490 px), Inter 700, 46-48 px, tengah, bayang hitam kuat + jalur gelap lembut di belakang.
- Didedahkan **perkataan demi perkataan** ikut VO, dalam kumpulan frasa pendek.
- Warna: **putih** = sudah disebut, **kelabu** (38%) = akan datang, **merah `#ff2d46`** = kata kunci.
- Semua kad mesti berakhir di atas y ≈ 1420 supaya tak tutup caption. Jangan turunkan caption lagi (UI TikTok di bawah).

### Lain-lain
- **Karikatur pemimpin** (bila perlu): karikatur AI badan penuh kepala besar, gaya sama untuk semua, mesti **berdepan antara satu sama lain**.
  Plat nama besar. Tiada gambar sebenar yang dijadikan bobblehead.
- **B-roll AI:** dalam **tetingkap kecil berbingkai** (640×800, bingkai putih 3 px, bucu bulat) atas peta, label kecil "ILUSTRASI · AI".
  Jangan skrin penuh.
- **Denyut merah skrin penuh** pada saat impak (perkataan hook, nombor besar).
- **Outro:** gelap, "JANGAN TERLEPAS", pil "Untuk part seterusnya [Follow] [Subscribe]" yang bertukar jadi "Following / Subscribed"
  dengan bunyi klik. Tiada nama channel.

### Fon
Inter (400/700/800), JetBrains Mono 700, EB Garamond (400/700, italik untuk nombor dan petikan).

### Palet
| Guna | Warna |
|---|---|
| Latar / angkasa | `#05070b` |
| Kad gelap | `#0e1015`, `rgba(10,12,17,.94)` |
| Merah (bahaya, kata kunci) | `#ff2d46` |
| Kuning (laluan, highlight) | `#ffce00` / `#ffcf4a` |
| Pink highlight | `rgba(255,64,110,.42)` |
| Teks kelabu | `#9aa3ad`, `#c9d0d8` |

---

## 2. Kamera dan gerakan

- **Satu shot kamera berterusan** dari awal sampai akhir, tiada potongan. Kamera terbang dari satu lokasi ke lokasi lain ikut VO
  (easing kubik, jarak berubah secara logaritma, "lompat" sikit ke atas bila jarak jauh).
- **Zoom punch** pada kata kunci: tolak masuk 8-18% atau tarik keluar 8-10% dalam 0.3 s, tahan, kembali perlahan 1.3 s.
  Kira-kira **15 punch seminit** (pengguna suka banyak zoom in/out).
- **Nafas perlahan** ±3.5% supaya peta tak pernah kaku.
- Subjek peta dianjak sedikit ke atas supaya tak tertutup kad di bawah.
- Elemen masuk dengan pop (skala 0.8 → 1 dengan sedikit lantun), keluar dengan pudar cepat.

## 3. Bunyi dan rentak

- **Rentak laju.** VO biasanya ~165-200 patah perkataan untuk 60-80 s. Tanya dulu sebelum lajukan VO.
- **VO mesti kuat dan jelas:** kompres + normalkan ke kira-kira −13 LUFS. Kesan bunyi (SFX) di bawah suara (side-chain duck).
- **SFX, setiap bunyi ada kejadian visual:** dengung rendah sepanjang video, whoosh pada terbang kamera dan zoom punch,
  hentakan pada tajuk slam dan cop, ping pada pin dan bendera, pop pada kad, tik-tik pada count-up, klik pada Follow/Subscribe.
- Outro 3 s selepas perkataan terakhir.

## 4. Peraturan kandungan

- Riset dulu; tanda setiap fakta ✅ (disahkan) / ⚠️ (lemah, guna ayat berlapik) / ❌ (buang). Senaraikan sumber.
- Kes jenayah / politik: **tiada nama atau wajah suspek**, guna "ditahan / didakwa / disyaki / belum dibicarakan".
- Bila sumber beri angka berbeza, tunjuk kedua-dua dengan sumbernya, atau guna ayat yang benar untuk kedua-dua.
- Jangan lukis laluan yang tiada sumber; kalau perlu, tag "ANGGARAN".
- Ending: tanya penonton soalan untuk komen (dua pilihan seimbang), bukan meneka siapa bersalah.
- Struktur skrip: **hook** (3 s pertama) → fakta → **re-hook** setiap ~15-20 s → sudut menarik → soalan ending.

## 5. Cara kerja (dengan berhenti untuk kelulusan)

1. Riset + nota fakta.
2. Skrip: jadual babak (VO + visual) + satu perenggan untuk rakam VO.
3. **Storyboard 9 frame → tunggu kelulusan.**
4. VO masuk → transkrip ikut perkataan → masa setiap babak → SFX.
5. **Preview 540×960 → tunggu kelulusan.**
6. Render akhir 1080×1920, MP4, audio −13 LUFS.

---

# VIDEO SEMASA: "Askar Israel Seludup Senjata dari Syria?"

**Panjang:** ~70 s · **Laluan kamera:** Levant → Bukit Golan (satelit tajam) → Galilee → Israel → Levant.

## Fakta utama (semua dari kenyataan rasmi / media, 13 Dis 2026)
- Shin Bet, polis Israel dan polis tentera (IDF) umumkan **berpuluh suspek ditahan dalam sebulan**: askar tetap, askar simpanan,
  orang awam utara Israel, beberapa warga Syria.
- Senjata dibawa masuk dari kawasan kampung Druze **Hader, Syria** (dekat sempadan Bukit Golan), guna **kenderaan tentera**,
  **sekurang-kurangnya 9 kali** (dakwaan).
- Dirampas: berpuluh pistol & raifal, **159 bom tangan**, **10,000-16,000 peluru** (ikut sumber), **12 RPG**, bahan letupan.
- Seorang **bapa 58 tahun** dari Peki'in didakwa simpan & jual; **dua anak lelakinya askar** Briged 810 "Gunung" (jaga sempadan Hermon).
- Senjata pergi ke **penjenayah di utara Israel**; Shin Bet beri amaran ia risiko keselamatan, termasuk keganasan.
- Sejak Dis 2024 IDF ada **9 pos dalam Syria** (kebanyakan dalam zon penampan PBB, sehingga ~15 km).
- **Kali kedua:** Nov 2025, kes sama di kampung sama, **6 askar didakwa**.
- **Mac 2025:** siasatan dalaman Shin Bet mengaku agensi itu **"gagal dalam misinya"** menghalang serangan 7 Oktober.

## Skrip VO (satu perenggan)

Senjata dari Syria… diseludup masuk Israel. Dan yang disyaki seludup? Askar Israel sendiri. Tiga belas Disember, Shin Bet, polis dan polis tentera Israel umumkan: berpuluh suspek ditahan dalam masa sebulan. Termasuk askar tetap dan askar simpanan. Yang dirampas: berpuluh pistol dan raifal, seratus lima puluh sembilan bom tangan, lebih sepuluh ribu butir peluru… dan dua belas roket RPG. Caranya? Sejak Disember dua ribu dua puluh empat, tentera Israel ada sembilan pos dalam Syria. Askar yang bertugas dekat kampung Hader didakwa guna kenderaan tentera… dan bawa senjata masuk, sekurang-kurangnya sembilan kali. Yang lebih mengejutkan: seorang bapa, lima puluh lapan tahun, didakwa simpan dan jual senjata ni dari rumahnya. Dua anak lelakinya? Askar dalam briged yang jaga sempadan tu sendiri. Senjata dijual pada penjenayah di utara Israel. Shin Bet sendiri beri amaran: senjata macam ni boleh sampai ke tangan pengganas. Tapi yang menarik… bukan musuh yang bongkar. Agensi Israel sendiri. Dan ni kali kedua. November tahun lepas, enam askar didakwa dalam kes sama, di kampung yang sama. Shin Bet pun pernah mengaku sendiri: mereka gagal halang serangan tujuh Oktober. Agensi yang sama… sekarang bongkar askar sendiri. Korang rasa: ni tanda sistem Israel masih berfungsi… atau tanda dah bocor dari dalam? Komen kat bawah.

## Storyboard (9 babak)

| # | Masa | Babak | VO | Visual |
|---|---|---|---|---|
| 01 | 0:00 | Hook | "Senjata dari Syria… yang disyaki seludup? Askar Israel sendiri." | Glob zoom ke Levant. Israel & Syria dicat bendera. Anak panah merah **Hader → Israel**. Tajuk slam: kuning "SENJATA DARI SYRIA", besar "MUSUH DALAM **SELIMUT?**". Denyut merah. |
| 02 | 0:07 | Siapa bongkar | "Tiga belas Disember, Shin Bet, polis dan polis tentera… berpuluh suspek ditahan…" | Kad berita tajuk asal Times of Israel ("…ring **involving IDF troops**, Syrians", highlight pink). 3 lencana pop: SHIN BET · POLIS · POLIS TENTERA. Kad statistik "BERPULUH · termasuk askar tetap & simpanan". |
| 03 | 0:15 | Senjata | "…159 bom tangan, lebih sepuluh ribu peluru… dua belas roket RPG." | Senarai ikon senjata (siluet ringkas) pop ikut VO, nombor merah count-up: BERPULUH · **159** · **10,000+** ("10K-16K ikut sumber") · **12**. |
| 04 | 0:24 | Caranya | "Sembilan pos dalam Syria… kenderaan tentera… sekurang-kurangnya sembilan kali." | Zoom dekat **Bukit Golan** (label "diduduki Israel sejak 1967"). Zon penampan PBB berjalur biru (ANGGARAN). Pin HADER & MAJDAL SHAMS, label Gunung Hermon. **Trak bergerak** ikut garis putus kuning, kaunter **×9**. Kad "9 POS · sehingga ~15 km". Tag "LALUAN ANGGARAN". |
| 05 | 0:36 | Re-hook 1: keluarga | "Seorang bapa, 58 tahun… dua anak lelakinya askar…" | Anak panah Hader → **PEKI'IN** (ANGGARAN). Ikon rumah-stor. Siluet **bapa + 2 askar** (tiada wajah, tiada nama), "BRIGED 810 'GUNUNG'". Cop **DIDAKWA**. |
| 06 | 0:45 | Ke mana | "Dijual pada penjenayah di utara Israel… tangan pengganas." | Garis merah bercabang dari Peki'in dengan ping merah, tag "→ PENJENAYAH DI UTARA ISRAEL". Kad petikan Shin Bet & polis, highlight "risiko besar kepada keselamatan negara". |
| 07 | 0:52 | Re-hook 2: agensi sendiri | "Bukan musuh yang bongkar. Agensi Israel sendiri… kali kedua…" | Timeline **NOV 2025 (6 askar didakwa) → DIS 2026 (berpuluh ditahan)**. Hader berdenyut dua kali. Cop **KALI KE-2**. "DIBONGKAR OLEH AGENSI ISRAEL SENDIRI" + 3 lencana. |
| 08 | 1:00 | Pola | "Shin Bet pun pernah mengaku gagal halang serangan tujuh Oktober…" | Kamera undur ke seluruh Israel, pin **GAZA · 7 OKTOBER 2023**. Kad petikan Ketua Shin Bet (Mac 2025): "gagal dalam misinya". Lencana Shin Bet "SIASAT DIRI SENDIRI" + 🔍, pil "MAC 2025 → DIS 2026". |
| 09 | 1:07 | Ending | "Tanda sistem berfungsi… atau bocor dari dalam? Komen." | Undian: 🧹 **SISTEM BERFUNGSI** (hijau) / 🕳️ **BOCOR DARI DALAM** (merah). **KOMEN ↓**. Kemudian outro Follow + Subscribe. |

## B-roll AI (pilihan, untuk tetingkap kecil)
1. Malam, sempadan berbukit berbatu, trak tentera bergerak perlahan tanpa lampu, debu, kamera jauh. 9:16, 5 s, tiada teks, tiada bendera, tiada wajah.
2. Peti kayu dibuka perlahan, nampak bom tangan dan peluru dalam jerami, cahaya lampu suluh. 9:16, 5 s, tiada teks.

## Sumber
- Times of Israel, 13 Dis 2026: https://www.timesofisrael.com/shin-bet-says-it-uncovered-major-gun-smuggling-ring-involving-idf-troops-syrians/
- JNS, 13 Dis 2026: https://www.jns.org/news/israel-news/idf-soldiers-civilians-indicted-over-syria-arms-smuggling
- Jerusalem Post (analisis): https://www.jpost.com/middle-east/article-918032
- Times of Israel, Nov 2025: https://www.timesofisrael.com/four-idf-soldiers-charged-with-trafficking-weapons-from-syria-into-israel/
- Ynet, Nov 2025: https://www.ynetnews.com/article/bjqafuoxwe
- NPR, Mac 2025 (Shin Bet & 7 Okt): https://www.npr.org/2025/03/05/nx-s1-5318591/israel-shin-bet-security-failure-october-7-attack
- Imej satelit: Sentinel-2 cloudless by EOX IT Services GmbH (CC BY 4.0), letak kredit dalam caption.
