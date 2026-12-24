# "Titah Dijunjung?" (style MERAH BIRU)

Status: final 1080p dirender (54 s, VO Cartesia 51.7 s). Fakta setakat 24 Dis 2026. Gambar: `boards/storyboard.png`.

## Skrip (seperti dalam VO)

Cuba dengar ayat ni. Apabila memerlukan Raja, titah dijunjung. Apabila titah menghalang kepentingan mereka, Raja pula mahu diajar!
Siapa cakap? Akmal Saleh, Ketua Pemuda UMNO. September lepas, sasarannya pemimpin PH.
November, isu Najib. Akmal kata, proses mahkamah jangan jadi alasan tangguh titah. Siap nak buat laporan polis.
24 Disember, Agong bertitah lagi. Semua menteri dan timbalan menteri, kekal dalam kerajaan. Demi kestabilan negara.
UMNO jawab, junjung kasih. Tapi tujuh menteri, lima timbalan menteri, tetap letak jawatan.
Hujahnya? Surat dah hantar, ikut Perlembagaan. Keputusan parti, tunggu 9 Januari.
Jadi, bila titah kena pada parti sendiri, apa pula kata Akmal?
Prinsip yang sama, masih terpakai?
Tak perlu ulas panjang. Hayati balik ayat dia sendiri.

## Fakta
- ✅ Petikan babak 1 dan 9: Ucapan Dasar Pemuda UMNO, 10 Sept 2026, perenggan 26 (teks penuh di UMNO Online). Konteks: pemimpin PH.
  https://umno-online.my/2026/09/10/ucapan-dasar-ketua-pergerakan-pemuda-umno-dr-akmal-saleh/
- ✅ 7 Nov 2026, isu Najib: rujukan mahkamah "tidak wajar dijadikan alasan untuk menangguhkan pelaksanaan titah"; Pemuda akan buat laporan polis.
  Ayat laporan (parafrasa UMNO Online), jadi kad tak pakai tanda petik.
  https://umno-online.my/2026/11/07/isu-najib-junjung-titah-laksanakan-segera-dr-akmal/
- ✅ 24 Dis 2026, titah semua menteri dan timbalan menteri kekal (Bernama).
  https://umno-online.my/2026/12/24/agong-titah-semua-menteri-timbalan-menteri-kekal-dalam-pentadbiran-kerajaan/
- ✅ UMNO: menjunjung kasih, tetapi 7 menteri + 5 timbalan sudah serah surat (Perkara 43(5), 43A(3)); PAU Khas 9 Jan 2027.
  https://umno-online.my/2026/12/24/umno-junjung-kasih-titah-agong-pau-khas-diadakan-9-jan/
- ⚠️ Tiada kenyataan Akmal tentang titah 24 Dis dijumpai. Disemak semula sebelum render; semak sekali lagi sebelum upload.
- ❌ TAK DIPAKAI: "Kamu sanggup menderhaka kepada Sultan kami, kamu memang babi betul!" (poster Info Rakyat). Tiada sumber asal dijumpai.
- Bidasan yang mungkin datang: titah Nov ialah kuasa pengampunan (Perkara 42), titah 24 Dis tentang Kabinet. Babak 6 tunjuk hujah UMNO.

## Gambar
- `akmal-*.jpg`: dipotong daripada poster yang dibekalkan pengguna. ⚠️ Jurugambar dan lesen tak diketahui.
- `istana*.jpg`: Azreey, Wikimedia Commons, CC BY-SA 4.0 (dipotong, hitam-putih).

## Bina semula
`python3 tools/build.py && python3 tools/make_sfx.py`, kemudian `npx hyperframes@0.9.6 render --quality delivery`.
Cover: `node boards/still.cjs boards/cover.html cover.jpg`.
