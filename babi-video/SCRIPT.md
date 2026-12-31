# Kena kejar babi hutan, nok buat guane? (siri "Kalau kena, nok buat guane?", episod 3)

9:16, 61.2 saat, 1080×1920, 30 fps. Gaya sama macam `karan-video/` (style kalau kena). Fail siap: `renders/kena-kejar-babi-hutan.mp4` dan salinan muat naik `-upload.mp4` (tak masuk repo).

## Bina semula
Suara dan muzik tak disimpan dalam repo. Masa potongan dan sari kata ada dalam `assets/timing.js`; babak `S.k..` dalam `assets/film.js`.
1. Tengok satu gambar: `node tools/shot.mjs DIR 540 960 "k01:0.5,k09:1.2"`. Saat dikira dari mula babak.
2. Gambar dalam telefon: `node tools/shot.mjs DIR 540 1080 "k23s:0.5"`, salin jadi `assets/selfie.jpg`. Ulang kalau rupa orang atau anak babi berubah.
3. Bunyi: `python3 tools/make_audio.py SUARA.wav MUZIK.mp3` jadi `renders/mix.wav` (−14 LUFS).
4. Semak dulu: `bash tools/preflight.sh DIR` (3 gambar saiz penuh setiap babak). Jangan jalankan render lain serentak, pelayar boleh mati kehabisan memori.
5. Gambar bersih: `bash tools/plate.sh 4` (lebih kurang sejam pada 4 CPU, boleh disambung kalau terhenti).
6. Sari kata: `node tools/overlay.mjs renders/text 0 1836`. Tukar sari kata tak perlu render 3D semula.
7. Imbas dan gabung: `python3 tools/scan.py renders/plate 30`, kemudian `bash tools/final.sh clean`.

Perangkap yang dah jumpa: nama pemalar `SH` (masa pengatup) pernah ditindih oleh objek lain, dan motion blur mati tanpa ralat. Warna lubang hidung mesti ditentukan ikut kedudukan, bukan ikut warna bentuk yang ditolak.

Idea utama: caranya **terbalik** dengan episod 1. Anjing: jadi pokok, jadi batu. Babi hutan: panjat pokok, jangan jadi batu.

## Untuk dirakam: loghat Ganu (satu perenggan)
Kalu babi hutang kejar mung, jangang jadi pokok! Tu untuk anjing. Kali ni, panjat pokok. Die lari laju, mung dok leh lawang. Die pernoh masuk mall, masuk kedai sukang pulok tu. Tapi kasuk lari, die dok beli pong. Kaki die pendek, dok pandai panjat. Tapi die buleh panjang kaki kat batang pokok. Jadi naik tinggi, lebih tinggi dari orang. Pegang kuak-kuak. Pernoh jadi, orang jatoh dari pokok, pahtu kene sondol. Dok dang panjat? Berdiri, hadak die, lawang. Kayu buleh, kerusi buleh. Ade orang guna tripod kamera. Bakpe dok leh jatoh? Siung die paras pehe mung. Situ ade salur daroh besor. Jatoh jugok? Jangang jadi batu! Baring telentang, tendang muncung die laju-laju. Macang kayuh basikal. Selalunye, dok sapa seminit. Die nok gi, biar die gi. Jangang gi kejar balik pulok. Luke? Tekang kuak, telefong sembilang sembilang sembilang. Kalu nampok anok die belang-belang comey, jangang selfie. Mok die ade dekat situ. Hantar ke member mung, hok baru habih belajo jadi pokok!

## Versi bahasa biasa (untuk sari kata)
Kalau babi hutan kejar kau, jangan jadi pokok! Itu untuk anjing. Kali ni, panjat pokok. Dia lari laju, kau tak boleh lawan. Dia pernah masuk mall, masuk kedai sukan pulak tu. Tapi kasut lari, dia tak beli pun. Kaki dia pendek, tak pandai panjat. Tapi dia boleh tegak kat batang pokok. Jadi naik tinggi, lebih tinggi dari orang. Pegang kuat-kuat. Pernah jadi, orang jatuh dari pokok, lepas tu kena sondol. Tak sempat panjat? Berdiri, hadap dia, lawan. Kayu boleh, kerusi boleh. Ada orang guna tripod kamera. Kenapa tak boleh jatuh? Siung dia paras paha kau. Situ ada salur darah besar. Jatuh juga? Jangan jadi batu! Baring telentang, tendang muncung dia laju-laju. Macam kayuh basikal. Selalunya, tak sampai seminit. Dia nak pergi, biar dia pergi. Jangan pergi kejar balik pulak. Luka? Tekan kuat, telefon 999. Kalau nampak anak dia belang-belang comel, jangan selfie. Mak dia ada dekat situ. Hantar kat member kau, yang baru habis belajar jadi pokok!

## Babak
| # | Suara | Gambar | Lawak |
|---|---|---|---|
| 1 | jangan jadi pokok | Kawan baju putih berdiri "jadi pokok" macam episod 1; babi hutan meluru, tak berhenti langsung | ya |
| 2 | tu untuk anjing | Anjing coklat episod 1 angguk; babi langgar kayu tanda bergambar pokok | ya |
| 3 | panjat pokok | Dia pecut dan panjat, selipar tercabut | ya |
| 4 | lari laju | Babi potong orang yang tengah lari, debu naik | |
| 5 | masuk mall, kedai sukan | Babi jalan depan rak kasut, tengok, blah. Tiada nama mall atau jenama | ya |
| 6 | kaki pendek, tak pandai panjat | Babi berdiri di batang pokok, muncung sampai lebih kurang 1.5 m; kaki orang betul-betul atas tu | |
| 7 | lebih tinggi dari orang | Garis paras kepala orang; dia naik lagi sedahan | |
| 8 | pernah jadi, orang jatuh | Tangan tergelincir, sebelah selipar jatuh. Muzik senyap, tiada lawak, tak tunjuk orang kena sondol | |
| 9 | berdiri, hadap, lawan | Kaki kejap, kerusi plastik jadi perisai, kemudian tripod kamera | ya |
| 10 | siung paras paha | X-ray kaki: siung dan salur darah paha pada paras yang sama | |
| 11 | jangan jadi batu | Batu episod 1 muncul, palang merah | ya |
| 12 | telentang, tendang muncung | Baring, kaki menghala babi, tendang laju; sekejap bertukar jadi kayuh basikal | ya |
| 13 | tak sampai seminit; biar pergi | Babi pusing masuk semak; kawan baju oren nak kejar, kena tarik baju | ya |
| 14 | luka: tekan, 999 | Kain ditekan kuat di paha, telefon 999. Darah sikit saja | |
| 15 | anak belang comel, jangan selfie | Telefon nak selfie dengan anak babi; kamera pusing, mak dia ada di belakang | ya |
| 16 | baru habis belajar jadi pokok | Kawan baju oren berdiri jadi pokok, semua orang lain dah atas pokok | ya |

## Fakta dan sumber
| Fakta | Sumber |
|---|---|
| Babi hutan lari lebih laju dari orang. Kalau dekat: panjat sekurang-kurangnya 6 kaki (1.8 m). Dia tak pandai panjat, tapi yang besar boleh naikkan kaki depan di batang dan capai 4–5 kaki (1.2–1.5 m) | [Mayer 2013, 412 serangan (PDF, dibaca penuh)](https://www.osti.gov/servlets/purl/1124777) |
| Tak boleh lari: hadap, lawan dengan apa yang ada (tripod kamera, kerusi, basikal, tongkat, parang), kekal berdiri. Jatuh: telentang, kaki menghala babi, tendang hujung muncung. Kebanyakan serangan kurang seminit. Bila dia pergi, jangan kejar atau halang laluan | sama |
| Mulut babi semasa serang lebih kurang 52–106 cm dari tanah. Kaki paling kerap cedera (39%). Orang dewasa yang maut: biasanya salur darah femoral di paha putus | sama |
| Orang jatuh dari pokok lalu diserang: Lipis, Pahang, seorang pemburu cedera parah di paha dan meninggal | [RTM](https://berita.rtm.gov.my/?p=134266) |
| Babi hutan masuk mall Alamanda, Putrajaya, Disember 2020, dalam kedai sukan | [SAYS](https://says.com/my/seismik/video-bila-babi-hutan-window-shopping-dekat-alamanda-komen-netizen-bikin-pecah-perut), [Coconuts KL](https://coconuts.co/kl/news/wild-boar-casually-strolls-into-putrajaya-mall-video) |
| Jauhi anak babi; induk mungkin pertahankan anak. Bertenang, undur perlahan | [NParks Singapura](https://nparks.gov.sg/-/media/nparks-real-content/learning/posters/advisory-on-wild-boars.pdf) (petikan carian), [AFCD Hong Kong](https://www.afcd.gov.hk/english/conservation/con_fau/con_fau_nui/con_fau_nui_pig/con_fau_nui_pig.html) |
| Pendarahan: tekan terus dengan kain bersih, cari bantuan kecemasan | [Palang Merah Amerika](https://www.redcross.org/take-a-class/resources/learn-first-aid/animal-bites) (petikan carian) |

## Percanggahan antara sumber
- Kalau babi masih jauh, Mayer kata cuba lari; NParks, AFCD dan nasihat Perancis kata jangan lari, undur perlahan. Skrip cakap pasal yang **dah mengejar** sahaja.
- Kelajuan: 40 hingga 56 km/j ikut laman. Skrip cuma kata "laju", tiada angka.
- Belum jumpa panduan langkah demi langkah dari PERHILITAN.

## Jangan sebut
- Nama, umur atau bangsa mangsa Lipis dan Ipoh. Babak 8 tiada lawak.
- "Panjat pokok confirm selamat". Kes Lipis tu mangsa memang dah panjat.
- Nama mall dan jenama kasut dalam gambar.
