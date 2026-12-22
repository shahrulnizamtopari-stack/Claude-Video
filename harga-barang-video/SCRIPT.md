# RM101 Jadi RM123 — skrip draf 1
Style: kertas koyak kuning-hitam (look baru, diadaptasi daripada `inflation-basket-shrink`, doorlessai/explainer-video, MIT).
Anggaran 66 saat, 9:16. Status: storyboard, tunggu kelulusan.

1. Awal 2022, dua belas barang dapur ni, RM101.
2. Sekarang? Barang yang sama, RM123.
3. Sardin naik RM2.90. Kopi naik enam ringgit. Beras sepuluh kilo, naik tujuh ringgit.
4. Tapi tak semua naik. Gula dengan minyak paket, sama je. Ayam pula, murah sikit.
5. Kalau kau masih bawa RM101, kopi tu kena keluar dari bakul.
6. Habis tu, kenapa data rasmi kata inflasi cuma 1.9 peratus? Sebab inflasi rendah bukan maksudnya harga turun. Harga tetap naik, cuma perlahan.
7. Dan makanan naik lagi laju. Dalam 15 tahun, harga keseluruhan naik 32 peratus. Makanan, 52.
8. Jadi RM100 kau hari ni, beli makanan macam RM66 dulu.
9. Ada satu lagi cara harga naik, tapi tag harga tak berubah. Isi dia yang kurang.
10. RM5 untuk 500 gram, jadi 450 gram. Setiap gram, kau bayar 11 peratus lebih.
11. Lepas ni, jangan tengok tag je. Bahagi harga dengan gram. Kadang-kadang yang nampak mahal, sebenarnya lebih murah.
12. Barang apa yang kau rasa paling naik? Komen.

## Sumber dan kiraan (dimuat turun 22 Dis 2026)
- Bina semula frame: `python3 tools/build_scene.py`, `node tools/shoot.mjs`, `node tools/board.mjs`.
- 1–5: PriceCatcher KPDN (data.gov.my), Jan 2022 lawan Nov 2026. Setiap barang: harga median setiap kedai, hanya kedai yang ada dalam kedua-dua bulan (194–914 kedai), kemudian median semua kedai. Ulang kiraan: `tools/check_data.py`.

| Barang | Jan 2022 | Nov 2026 |
|---|---|---|
| Ayam standard 1kg | 8.99 | 8.50 |
| Telur gred A, 30 biji | 12.90 | 15.00 |
| Beras import 5%, 10kg (Rambutan) | 28.98 | 35.99 |
| Minyak masak paket 1kg | 2.50 | 2.50 |
| Gula kasar 1kg | 2.85 | 2.85 |
| Tepung gandum 1kg (Sauh) | 2.50 | 3.20 |
| Sardin 425g (Cap Ayam) | 8.40 | 11.30 |
| Santan 200ml (Kara) | 3.00 | 3.90 |
| Serbuk kari 250g (Adabi) | 4.95 | 6.50 |
| Mi segera kari 5 paket (Maggi) | 4.29 | 5.00 |
| Bawang besar Holland 1kg | 4.00 | 4.30 |
| Kopi 200g (Nescafe Classic) | 17.70 | 23.73 |
| **Jumlah** | **101.06** | **122.77 (+21.5%)** |

- Bakul ini pilihan kami, bukan purata rasmi. Dalam tempoh sama, indeks makanan DOSM naik 14.6% dan indeks keseluruhan 10.2%.
- 5: 122.77 − 23.73 = 99.04.
- 6: DOSM, inflasi Nov 2026 = 1.9% (137.6 lawan 135.1); The Star, 18 Dis 2026.
- 7–8: DOSM `cpi_2d.csv`, Nov 2011 → Nov 2026. Makanan & minuman 106.3 → 161.6 (+52.0%). Keseluruhan (barang dan perkhidmatan) 104.1 → 137.6 (+32.2%). 106.3 ÷ 161.6 = RM65.78.
- 9–11: contoh kiraan, bukan produk sebenar. Tiada kes jenama Malaysia yang disahkan ditemui, jadi jangan sebut jenama. 500 ÷ 450 − 1 = 11.1%. RM5.30 ÷ 500g = 1.06 sen; RM5 ÷ 450g = 1.11 sen.
