# Siapa Telefon Polis? (isu UTeM) · style KAD BERITA

Skrip yang dirakam sebut "universiti" di beberapa tempat ganti "UTeM", dan berakhir dengan "Komen". Fakta setakat 1 Jan 2027. Semak semula sebelum post.

## Skrip VO

**1. Hook**
Siang, pelajar UTeM berhimpun. Malam itu juga, polis masuk ke asrama. Tiga pelajar diuji air kencing. Keputusannya? Ketiga-tiganya negatif. Jadi, siapa yang hubungi polis?

**2. Punca**
Undur sikit. Tujuh belas Disember, enam staf UTeM dibuang kerja. Lima daripadanya staf akademik. Kata universiti, antara kesalahannya: ponteng, mengugut, dan ceroboh sistem untuk ubah markah. Kelima-lima staf akademik itu menafikannya, dan sudah pun fail rayuan.

**3. Malam kejadian**
Tiga puluh satu Disember, pelajar berhimpun menuntut ketelusan. Kira-kira sembilan malam, polis narkotik datang.

**4. Dua versi**
Liga Mahasiswa Malaysia kata, yang diperiksa ialah penganjur himpunan. UTeM kata, tiada kaitan. Ini susulan laporan pelajar lain tentang dadah. Tapi Ketua Polis Melaka kata, yang hubungi balai ialah Polis Bantuan UTeM.

**5. Hati-hati**
Dua-dua boleh jadi betul. Mungkin pelajar lapor pada polis bantuan dulu. Tapi setakat ini, itu belum dijelaskan. Dan dakwaan ini satu balas dendam pun, belum terbukti.

**6. Penutup**
Ujian dah selesai. Soalan belum. Apa asas maklumat itu? Pada anda: A, penjelasan UTeM dah cukup. B, perlu siasatan bebas. Komen A atau B.

## Headline cadangan asal (yang dipakai: `assets/story.js`)

1. SIANG BERHIMPUN / MALAM DISERBU?
2. 3 DIUJI / 3 NEGATIF
3. SIAPA HUBUNGI / POLIS?
4. 6 STAF / DIBUANG KERJA
5. MEREKA NAFI / FAIL RAYUAN
6. 31 DISEMBER / 9 MALAM
7. KATA UTeM / "TIADA KAITAN"
8. KATA POLIS / POLIS BANTUAN
9. BALAS DENDAM? / BELUM TERBUKTI
10. KOMEN / A ATAU B

## Semakan fakta

| Ayat | Status | Sumber |
|---|---|---|
| 3 pelajar diuji, kira-kira 9 malam 31 Dis, semua negatif, tiada tangkapan | ✅ | Bernama, Malay Mail |
| 6 staf (5 akademik, 1 pentadbiran) dibuang, kuat kuasa 17 Dis | ✅ | Pengerusi LPU, melalui Newswav |
| Senarai kesalahan | ✅ sebagai kata universiti | sama |
| 5 staf akademik menafikan | ✅ menurut Maszlee Malik | Malaysia Tribune |
| 5 staf akademik fail rayuan | ✅ | Sinar Harian |
| Pelajar yang diperiksa ialah penganjur himpunan | ⚠️ kata Liga Mahasiswa Malaysia | Malaysiakini |
| Susulan laporan pelajar lain, tiada kaitan himpunan | ⚠️ kata UTeM | Bernama |
| Polis Bantuan UTeM hubungi Balai Durian Tunggal | ✅ kata Ketua Polis Melaka | Newswav (1 Jan) |
| Pelajar lapor pada polis bantuan dulu | ❔ andaian, skrip guna "mungkin" | tiada |
| Balas dendam | ❌ belum terbukti, UTeM menafikan | tiada |

Sengaja ditinggalkan: dakwaan telefon dirampas / gambar dipadam (belum disahkan), nama pensyarah dan pelajar,
jawatan wakil MPP yang didakwa (mereka negatif, jangan kaitkan sesiapa dengan dadah), nama "Himpunan UTeMku Sayang" (tiada dalam laporan yang dibaca).
Gambar bilik asrama yang tular: jangan guna, atau kaburkan wajah.

## Binaan

- Latar: 4 set 3D (`assets/sets.js`) dirender sekali ke `assets/clip/` (tiada dalam git). Bina semula:
  `node tools/sets.cjs seq kampus:112 malam:92:0.1 pintu:145 malam2:90 dewan:130 kampus2:118 koridor:112`
- Kemudian: `python3 tools/make_audio.py && tools/mix.sh`, `tools/final.cjs` (plate + caps), `tools/verify.cjs`, `tools/finish.sh`.
- Plak kad, figura dan tulisan pada sepanduk ialah ilustrasi, bukan bukti kejadian.
