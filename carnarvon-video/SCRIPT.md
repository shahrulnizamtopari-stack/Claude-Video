# "Mana Batang Besi Tu?" (kes Lorong Carnarvon) — skrip draf 1
Untuk Animoro Studio. Teks VO: `VO.txt`. Status: tunggu kelulusan skrip dan VO.
Cadangan style: Globe Merah + rumah 3D dibelah (tiada orang, tiada darah, tiada babak pukul).

## Sumber
- ✅ Didakwa 22 Dis 2026, Seksyen 302, Mahkamah Majistret George Town; tiada pengakuan direkodkan; tiada jaminan; sebutan 22 Feb 2027 (Kosmo, FMT 22 Dis).
- ✅ 15 Dis 2026, kira-kira 6.30 petang, Lorong Carnarvon (pertuduhan, Kosmo / FMT). Polis dapat panggilan kira-kira 7 malam.
- ✅ Mangsa ditemui terbaring cedera di atas kerusi; suspek ditahan di lokasi (Ketua Polis Timur Laut: FMT, Kosmo, Media Selangor 15 Dis).
- ✅ Hukuman: mati, atau penjara 30 hingga 40 tahun dan tidak kurang 12 sebatan (Kosmo).
- ⚠️ Batang besi, si ibu lari keluar, anak perempuan telefon polis: cerita si ibu (Newswav, tajuk "Dia tanya di mana batang besi"). Polis kata punca pergaduhan belum dikenal pasti. Mesti kekal "menurut ibunya".
- ⚠️ "Tiga bulan keluar penjara": Harian Metro dan Berita Harian 22 Dis. FMT pula tulis "selepas menjalani hukuman tiga bulan". Pakai "dilaporkan".
- ⚠️ Umur mangsa: 58 (pertuduhan), 60 (polis), 62 (keluarga). Guna 58 di skrin sahaja.

## Peraturan untuk kes ini
- Sentiasa "didakwa", bukan "bunuh". Belum disabitkan.
- Tiada nama penuh, muka, nombor rumah atau gambar keluarga. Rekod lampau dan ayat ugutan yang dilaporkan tidak dimasukkan (kes masih di mahkamah).
- Jangan kata dadah punca kejadian: tiada sumber.

## Yang dibina (final 1080x1920, 54.4 s)
- Gaya Globe Merah + props 3D kes (assets/props.js: gate, rod, house, chair, cuffs, gavel, scales). Shot dan masa: `assets/story.js`.
- Gambar sebenar: van penjara, Lebuh Carnarvon, kereta polis, Mahkamah Tinggi P. Pinang, jeriji (lesen: `assets/photos/CREDITS.md`). Semua berlabel gambar hiasan.
- Suspek = siluet sahaja, "DIDAKWA · BELUM DISABITKAN". Tiada gambar berlesen bebas; gambar media berhak cipta.
- Semak cepat: `python3 tools/sheet.py out.jpg 7 t1 t2 ...`. Render: `tools/final.cjs` empat bahagian, kemudian `tools/remix_music.sh`.
