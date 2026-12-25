# Atap Bocor (46.4 s, style Globe Merah)

VO pengguna (43.68 s, 25 Dis 2026). Masa perkataan: `assets/transcript.json`; masa shot: `assets/story.js`.

> Bukan tebuk atap, tapi atap bocor. Itu kata Presiden PAS, Abdul Hadi Awang, hari ini di Marang bila ditanya pasal kemelut
> kerajaan perpaduan. Lepas jumpa Ahmad Zahid di Kajang, Abdul Hadi tampil terbuka sokong UMNO keluar kerajaan dan gesa pilihan
> raya umum ke-16 disegerakan. Beliau dakwa kerajaan sekarang guna pendekatan tak demokratik, termasuk jawatan kabinet dan GLC,
> semata-mata nak kekal berkuasa. Pasal Muafakat Nasional pula, Abdul Hadi kata kerjasama lama tu belum capai matlamat sepenuhnya,
> tapi gabungan baharu kena lebih luas, libatkan semua rakyat. Dalam masa sama, kerajaan Anwar sebelum ni tegas, masih ada
> majoriti untuk tadbir sampai habis penggal. Jadi kau rasa perlu ke pilihan raya umum diawalkan?

## Fakta

| Baris | Status | Sumber |
|---|---|---|
| "Apa yang berlaku sebelum ini bukan tebuk atap, tetapi atap bocor…" (sidang media di Rusila, Marang, 25 Dis) | ✅ petikan terus | harakahdaily.net/2026/12/25/atap-bocor-akibat-pergolakan-dalaman ; Berita Harian 1775460 |
| Jumpa Zahid di rumahnya, Country Heights, Kajang (dilapor 24 Dis) | ✅ | Malay Mail 248306 ; Malaysiakini 917103 |
| Sokong UMNO tarik diri, PRU16 disegerakan (jika bajet dan proses demokrasi mengizinkan) | ✅ | Kosmo 25 Dis |
| "…pendekatan yang tidak demokratik iaitu memujuk", contoh menteri dan GLC | ✅ petikan terus | Utusan, Dis 2026 |
| "semata-mata nak kekal berkuasa" | ⚠️ rumusan, bukan petikan terus. Di skrin: "DAKWAAN HADI · BUKAN PETIKAN TERUS" | – |
| "Saya tidak kata Muafakat Nasional gagal. Kerja kita sebelum ini belum selesai." | ✅ petikan terus | Harakahdaily, FMT 25 Dis |
| Anwar: masih ada 126 daripada 218 ahli, habiskan penggal (kenyataan 21 Dis) | ✅ dakwaan Anwar, belum diundi di Dewan | lihat `umno-keluar-video/` |

Gelang 70 % pada shot "belum selesai" dan grid orang hanyalah ilustrasi, bukan data.

## Foto

- Abdul Hadi Awang (2026): Aremerare, CC BY 4.0, Wikimedia Commons (latar dibuang)
- Ahmad Zahid Hamidi: Taufik (Tofeiku), CC0
- Anwar Ibrahim: Cabinet Public Relations Office Jepun, CC BY 4.0 (latar dibuang)

## Bina semula

`python3 tools/make_sfx.py && python3 tools/make_music.py`, `node tools/final.cjs out.mp4 t0 t1 30` (tiga bahagian serentak),
concat, `tools/remix_music.sh clean.mp4 out.mp4 46.4`.
