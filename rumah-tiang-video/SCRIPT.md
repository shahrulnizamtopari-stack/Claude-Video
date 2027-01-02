# Rumah Atas Tiang (style TAPI… JADI, page Tahu Dok?)

Status: **siap** (66.4 s, 1992 frame, 24 shot, 1080×1920). Skrip diluluskan, suara dirakam sendiri (loghat Terengganu), kapsyen guna BM standard.
Masa sebenar setiap shot ada dalam `assets/timing.js`; gambar setiap shot dalam `assets/film.js`. Senarai di bawah ialah rancangan asal 22 shot.

## Skrip untuk dirakam

> Kalau kau bina rumah kayu atas tanah, kau ada tempat berteduh.
> Tapi bila musim tengkujuh, air sungai naik sampai ke lantai.
> Jadi kau angkat rumah tu atas tiang. Air lalu di bawah, kau tidur di atas.
> Tapi kaki tiang tertanam dalam tanah lembap. Lama-lama, dia reput dari bawah.
> Jadi kau alas setiap tiang dengan batu. Kayu tak sentuh tanah lagi.
> Tapi hujan lebat bertakung atas bumbung yang landai, lalu menitik masuk.
> Jadi kau buat bumbung curam, atap nipah berlapis-lapis. Air meluncur turun sebelum sempat meresap.
> Tapi siang hari, udara panas naik, dan terperangkap bawah bumbung tinggi tu.
> Jadi kau buka lubang angin di hujung bumbung, pada tebar layar. Panas keluar di atas, angin sejuk masuk dari bawah lantai.
> Tapi bila ribut, hujan pun masuk ikut lubang yang sama.
> Jadi kau pasang bilah kayu condong. Angin lepas, hujan tertolak.
> Malam tu, air naik lagi. Hujan atas bumbung, sungai bawah lantai, dan kau tidur kering di tengah-tengah.

## Senarai shot

"Belah" = pandangan sisi rumah dipotong dua, kamera sama setiap kali.

| # | Ayat | Gambar | Kuning | Label |
|---|---|---|---|---|
| 1 | Kalau kau bina… | Dari belakang: kau pasang papan dinding terakhir, tepi sungai, hujan mula turun | TEMPAT BERTEDUH | |
| 2 | Tapi… tengkujuh | Dekat: air coklat menjalar masuk bawah pintu | | |
| 3 | sampai ke lantai | Belah: aras air naik melepasi lantai, tikar terapung | NAIK | |
| 4 | Jadi kau angkat | Tangan: tiang ditegakkan satu-satu, rumah naik | | |
| 5 | Air lalu di bawah | Belah: air mengalir bawah lantai, garis putih | | |
| 6 | Tapi kaki tiang | Dekat: pangkal tiang dalam lumpur, kayu jadi gelap | | |
| 7 | reput dari bawah | Belah bawah tanah: tiang lembut, rumah senget sikit | REPUT | |
| 8 | Jadi kau alas | Tangan: batu rata disorong bawah tiang | | PELAPIK |
| 9 | Tak sentuh tanah | Belah: celah antara kayu dengan tanah | | |
| 10 | Tapi hujan lebat | Atas: air bertakung atas bumbung landai | | |
| 11 | menitik masuk | Dalam: titik jatuh atas tilam, tompok basah merebak | MENITIK | |
| 12 | Jadi… curam | Tangan: atap nipah disusun lapis demi lapis | | |
| 13 | Air meluncur | Belah: bumbung tinggi, air lari ke cucur atap | | |
| 14 | Tapi siang hari | Luar: awan terbuka, matahari terik | | |
| 15 | terperangkap | Belah: haba oren berkumpul bawah bumbung, kau berpeluh | TERPERANGKAP | |
| 16 | Jadi… tebar layar | Tangan: papan hujung bumbung dibuka | | TEBAR LAYAR |
| 17 | Panas keluar | Belah: garis oren keluar atas, garis biru masuk lantai | | |
| 18 | Tapi bila ribut | Dalam: hujan menyerong masuk ikut lubang | MASUK | |
| 19 | Jadi… bilah | Tangan: bilah condong dipasang satu-satu | | |
| 20 | Angin lepas | Dekat, belah: angin lalu, titisan terpantul | | |
| 21 | Malam tu | Belah terakhir: semua berfungsi serentak, lampu minyak tanah | | |
| 22 | tidur kering | Kamera undur: rumah bercahaya atas air, hujan. 2-3 s tanpa suara | | Tahu Dok? |

## Fakta

| Dakwaan | Status |
|---|---|
| Tiang untuk elak banjir, haiwan, dan untuk angin | Disokong: en.wikipedia.org/wiki/Malay_house |
| Tiang beralas batu supaya jauh dari lembap tanah dan anai-anai | Blog sahaja: jomkampung.wordpress.com ("Kenapa Rumah Melayu Tinggi"). Dokumentasi Rumah Kutai Bota: tiang atas pelapik **masih** diserang anai-anai. Sebab tu skrip sebut reput saja. |
| Tebar layar bantu pengudaraan ruang bumbung | Disokong hasil carian (Berita Harian 2016, kajian UiTM), halaman asal belum dibaca |
| Udara panas naik, tarik udara sejuk ikut lantai | Disokong hasil carian (kajian pengudaraan rumah Melayu), halaman asal belum dibaca |
| Bumbung nipah curam supaya air cepat turun | **Belum ada sumber** |
| Bilah condong pada tebar layar tahan tempias | **Belum ada sumber** |

Urutan masalah dalam skrip ialah cara bercerita, bukan sejarah sebenar. Jangan tulis "mula-mula orang Melayu…".

## Render semula

```
mkdir /tmp/beku && cp -r rumah-tiang-video orang-v2 /tmp/beku            # beku dulu, jangan edit sambil render (orang dari orang-v2/)
for k in 0 1 2 3; do ROOT=/tmp/beku node /tmp/beku/rumah-tiang-video/tools/frames.mjs PLATE 1080 1920 --range 0 1992 4 $k & done   # sambung sendiri kalau terputus
node tools/pins.mjs pins.json && node tools/overlay.mjs OV pins.json     # lapisan kapsyen
python tools/make_audio.py suara.wav mix.wav                             # suara + hujan, air, ketukan, guruh
ffmpeg -framerate 30 -i PLATE/f%05d.jpg -framerate 30 -i OV/o%05d.png -i mix.wav -filter_complex "[0][1]overlay=format=auto,format=yuv420p" \
  -c:v libx264 -crf 17 -preset slow -c:a aac -b:a 256k -movflags +faststart final.mp4
```
Ubah kapsyen sahaja: buat semula `OV` dan gabung; 3D tak perlu render lagi.
