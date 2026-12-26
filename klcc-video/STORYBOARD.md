# KLCC: storyboard v2 (rupa realistik)

Status: tunggu kelulusan. Anggaran 74 s, 1080x1920, 30 fps, 19 syot. Masa sebenar ikut suara.
Kod syot: `v2/assets/film.js`, dunia 3D: `v2/assets/`. Bina semula: `cd v2 && node tools/stills.mjs ../boards/stills 1080 1920 1,2,3` (senarai syot), kemudian `python3 tools/make_board.py`.

| # | Masa | Suara | Gambar | Bunyi |
|---|---|---|---|---|
| 1 | 0:00.0-0:03.3 | Kau nak bina menara paling tinggi di dunia. | Menara konkrit naik tingkat demi tingkat dari tapak berlumpur. Kamera paras tanah, mendongak. | Dentum papak konkrit, makin laju |
| 2 | 0:03.3-0:07.4 | Tapi makin tinggi, makin kuat dia bergoyang bila kena angin. | Langit mendung. Angin tolak menara sampai melentur. | Tiupan angin pendek, besi berkeriut |
| 3 | 0:07.4-0:11.1 | Jadi kau guna konkrit yang super kuat. Goyang kurang. | Dekat dengan pekerja di tingkat 30. Konkrit basah dituang dari baldi kren ke dalam acuan tiang. | Konkrit basah dituang, ketuk padu |
| 4 | 0:11.1-0:14.0 | Tapi sekarang, berat dia dua kali ganda. | Menara menghentak tanah, turun sikit. Habuk keluar, tanah di bawah merekah. | Dentum berat, tanah merekah |
| 5 | 0:14.0-0:20.1 | Dan tanah bawah tu? Sebelah batu lembut, sebelah lagi batu reput. Macam berdiri tepi tebing. | Tanah dibelah. Kiri batu lembut, kanan batu kapur berlubang. Menara mula senget. | Batu kecil jatuh dalam lubang |
| 6 | 0:20.1-0:23.4 | Jadi kau alih satu tapak. Enam puluh meter. | Seluruh menara bergerak ke kiri, tinggalkan tapak lama bertanda merah. | Batu diseret, berhenti dengan dentum |
| 7 | 0:23.4-0:26.7 | Tapi batu keras masih jauh sangat ke bawah. | Kamera turun jauh ke bawah tanah sampai jumpa batu keras. | Titisan air, bunyi ruang dalam |
| 8 | 0:26.7-0:30.8 | Jadi kau tanam tiang konkrit, lebih seratus meter dalam tanah. | Tiang konkrit masuk ke bawah satu demi satu, macam akar. | Gerudi, hentak setiap tiang |
| 9 | 0:30.8-0:36.9 | Okey, dah kukuh. Tapi masa kau cuma enam tahun, dan kau kena siapkan dua menara. | Menara pertama dah tinggi, menara kedua baru bermula. Jentera penuh di tapak. | Detik jam, kren hidup |
| 10 | 0:36.9-0:41.0 | Jadi kau upah dua pasukan. Satu pasukan, satu menara. Lumba! | Dua menara naik berlumba, jaring hijau lawan jaring biru. Kamera ikut naik. | Hon tapak, ketukan besi dua belah |
| 11 | 0:41.0-0:45.1 | Tapi kalau satu menara terbakar, orang nak lari ke mana? | Lampu kecemasan merah. Orang berkumpul di tepi lantai, depan mereka kosong. | Loceng penggera, tapak kaki |
| 12 | 0:45.1-0:49.2 | Jadi kau pasang jambatan kat tengah. Tingkat empat puluh satu. | Jambatan diangkat dengan kabel dari bawah sampai tingkat 41. | Kabel tegang, klik masuk tempat |
| 13 | 0:49.2-0:53.7 | Tapi menara kiri goyang ke sana, menara kanan goyang ke sini. | Dua menara melentur ke arah bertentangan. Jambatan di tengah. | Besi berkeriut kiri dan kanan |
| 14 | 0:53.7-0:56.6 | Habis tu, kenapa jambatan tu tak patah? | Kamera masuk ke jambatan dari bawah. Semua bunyi berhenti. | Senyap, satu keriut kecil |
| 15 | 0:56.6-1:03.1 | Sebab kau tak ikat dia mati. Bila menara bergerak, hujung jambatan menggelongsor. Keluar, masuk. Macam laci. | Dekat hujung jambatan: gelongsor keluar dan masuk atas landasan. | Laci ditarik dan ditolak |
| 16 | 1:03.1-1:06.8 | Kaki dia pun boleh berpusing. Macam sendi lutut kau. | Dekat bebola di kaki jambatan, berpusing ikut gerak menara. | Sendi besi berpusing, klik halus |
| 17 | 1:06.8-1:09.2 | Kau baru je bina KLCC. | Kaca dan keluli menyapu naik ke puncak. KLCC siap, dilihat dari tasik. | Panel besi, tik tik tik ke atas |
| 18 | 1:09.2-1:10.2 | Tak. | Gambar jadi hitam putih dan kaku. | Satu ketukan, lepas tu senyap |
| 19 | 1:10.2-1:13.9 | Beribu pekerja yang bina. | Malam. Beribu pekerja berdiri menghadap menara yang menyala. Tahan dua saat, habis. | Tapak kaki ramai, berhenti serentak |

## Sengaja dibesar-besarkan atau dipermudahkan
- Goyangan menara dibesarkan banyak kali ganda supaya nampak.
- Bandar ikut tapak bangunan dan jalan sebenar (OpenStreetMap), tapi muka bangunan jiran dilukis ringkas.
- Warna jaring hijau dan biru untuk beza pasukan. Jentera, lapisan tanah, bilangan tiang, bentuk landasan gelongsor dan bebola kaki ialah ilustrasi.
- Syot 11 guna lampu kecemasan, bukan menara kembar terbakar (elak nampak macam 9/11).

## Masih kena buat masa build
- Syot panjang (5, 9, 15) perlu tukar sudut di tengah supaya ada gambar baru setiap 2-3 saat.
- Kredit OpenStreetMap di kad akhir.
- Baca penuh sumber untuk jambatan gelongsor dan kaki berpusing sebelum render akhir (lihat SCRIPT.md).
