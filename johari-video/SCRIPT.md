# Johari: masih UMNO ke tak? (final, 25 Dis 2026)

Style: Globe Merah · 51.3 s · 15 shot. VO pengguna 48.56 s (`assets/voiceover.mp3`).

## Skrip (VO)

> Selasa, dia letak jawatan. Khamis, dia kekal menteri. Malam tu juga, ada orang kata dia bukan lagi ahli UMNO.
>
> Ini Johari Ghani, Naib Presiden UMNO, Menteri Pelaburan, Perdagangan dan Industri.
>
> Dia hantar surat letak jawatan, ikut keputusan parti. Tapi lepas Agong bertitah semua menteri kekal, Johari kata dia menurut titah, sampai habis penggal.
>
> Lokman Adam, ahli Majlis Kerja Tertinggi UMNO, dakwa keahlian Johari gugur automatik. Katanya, itu keputusan mesyuarat parti.
>
> Johari balas: presiden pun tak kata apa-apa. Dia tegaskan, dia masih ahli, masih Naib Presiden.
>
> Setakat ni, belum ada pengesahan rasmi daripada UMNO. Semua mata sekarang pada sembilan Januari, perhimpunan khas UMNO.
>
> Jadi pada kau, Johari masih UMNO, atau dah terkeluar?

## Babak

| # | Visual | Tajuk di skrin |
|---|---|---|
| 1 | Kalendar SEL → KHA; surat jatuh, kerusi menteri berpusing balik, kad ahli UMNO retak pada "bukan lagi" | Masih UMNO? |
| 2 | Potret Johari, dua kad jawatan masuk | Ini: Johari Ghani. |
| 3 | Surat 22 DIS dihantar, kemudian kad titah 24 DIS (teks sahaja), cop KEKAL | Lepas titah: kekal menteri. |
| 4 | Potret Lokman (atau siluet), kad ahli bertukar kelabu, label DAKWAAN | Lokman: gugur automatik. |
| 5 | Kad petikan Kosmo disorot, kad ahli menyala semula | Johari: masih ahli. |
| 6 | Cop BELUM RASMI, kira detik ke 9 JAN | Penentu: 9 Januari. |
| 7 | Kad ahli separuh merah, separuh kelabu, KOMEN | Masih UMNO, atau terkeluar? |

## Fakta

| Baris | Status | Sumber |
|---|---|---|
| Selasa 22 Dis hantar surat letak jawatan, ikut keputusan MKT | ✅ | mStar, Kosmo, The Star 25 Dis |
| Khamis 24 Dis titah semua menteri dan timbalan kekal; Johari umum kekal hingga akhir penggal | ✅ | Malay Mail 248330 |
| Lokman (ahli MKT), siaran langsung 24 Dis: keahlian gugur automatik, keputusan MKT 21 Dis sebulat suara | ⚠️ dakwaan Lokman; tiada fasal perlembagaan parti disebut | Newswav / Sinar Daily 24 Dis |
| "Presiden pun tidak berkata apa-apa, jadi bagaimana orang yang bukan presiden hendak bercakap?" | ✅ petikan terus (VO memendekkan) | Kosmo 25 Dis |
| Masih ahli dan Naib Presiden | ✅ kenyataan Johari | Malay Mail 248440 |
| Belum ada pengesahan rasmi UMNO | ⚠️ setakat 25 Dis petang; semak semula sebelum render | – |
| Perhimpunan khas 9 Januari untuk tentukan pendirian parti | ✅ | FMT, Malaysiakini, The Star |

Jangan sebut: "menteri pertama / satu-satunya yang kekal" (tak disahkan). Soalan penutup sengaja bukan "ikut parti atau ikut titah",
supaya komen tak heret institusi diraja.

Kad ahli UMNO dan surat letak jawatan dalam video ialah ilustrasi, bukan dokumen sebenar. Bar penggal: Parlimen ke-15, 2022–2027.

## Foto

- Johari Abdul Ghani, sidang media EU–Malaysia Business Day, 13 Okt 2026: EU / Abdul Razak Latif, CC BY 4.0, Wikimedia Commons
  (P-070639-00-15; potret: latar dibuang)
- Lokman Noor Adam (2022): Thegreatrebellion, CC BY-SA 4.0, Wikimedia Commons (dipotong)

## Bina semula

`python3 tools/make_sfx.py && python3 tools/make_music.py`, `node tools/final.cjs out.mp4 t0 t1 30` (tiga bahagian serentak),
concat, `tools/remix_music.sh clean.mp4 out.mp4 51.3`.
