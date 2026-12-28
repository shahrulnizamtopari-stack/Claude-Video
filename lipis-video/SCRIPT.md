# "Berapa Saat Kau Ada?" (kes Pajero, Lipis, 27 Dis 2026)

Gaya: MAP ANIMATION versi jenayah malam + rekonstruksi 3D + foto berita sebenar. 65.07 s, VO asal pengguna (tidak dilajukan).
Fakta dan sumber: `research/lipis-pajero-2026.md`.

| Masa | Babak | Fail |
|---|---|---|
| 0:00 | Lampu kereta meluru, kiraan 3.0 ke 0.0 (hiasan soalan, bukan fakta kes) | `assets/drive.js` hook |
| 0:06 | Semenanjung → Pahang → Benta → pencawang Jerkoh, kad Sinar Harian, foto Bernama | `assets/map.js` |
| 0:17 | Pajero mengundur, enam tembakan ke arah tayar | drive.js ram |
| 0:28 | Laluan 6 km atas jalan sebenar | map.js |
| 0:31 | Hilux menghimpit motosikal | drive.js chase |
| 0:36 | Terbabas, 3 orang dalam Pajero | drive.js crash, map.js |
| 0:43 | Foto NST, kad Malaysiakini, cop PUNCA KEMATIAN BELUM DISAHKAN | map.js |
| 0:47 | Telefon lawan tempat kejadian, soalan, KOMEN, outro | index.html |

## Bina semula
1. Muat turun foto (URL dalam fail research) ke `assets/photos/`, sinar*.webp tukar ke jpg.
2. `tools/prep_geo.py <folder tile>` lalu `tools/sea_fix.py` hanya kalau data peta berubah (tile: `tools/fetch_tiles.py`, `tools/tiles.py`, `tools/route.py`).
3. `python3 tools/build_story.py && python3 tools/make_sfx.py`
4. Semak: `node tools/snap.cjs <folder> 1 4 <masa...>` (tak perlu server).
5. `npx hyperframes@0.9.6 render --quality delivery --workers 4 -o renders/lipis_raw.mp4`, kemudian `tools/remix_audio.sh renders/lipis_raw.mp4 renders/lipis_final_1080x1920.mp4 65.0667`
