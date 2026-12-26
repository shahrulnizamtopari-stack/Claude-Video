# Tapis R, v1 (KAU BINA, laut)

Storyboard siap, belum dirender. Enjin sama dengan `merdeka118-video/v1/`, dunia baru: laut.

- `assets/sea.js`: ombak (satu fungsi untuk shader dan benda terapung), air dibelah (`sea.cut` = satah z), dasar laut, ikan, cahaya. `sea.lvl` turunkan paras air untuk ribut.
- `assets/gl.js`: jarak air dikira untuk setiap permukaan (`WATER`). Permukaan laut sendiri guna `SEA_SURF` supaya corak cahaya bawah air tak naik ke atas.
- `assets/models.js`: kaki, bahagian atas, tongkang, bot tunda, kapal, kren, cerucuk, limbungan, kaki dibelah.
- `assets/film.js`: 23 syot. Gambar: `node tools/stills.cjs ../boards/stills 1080 1920 1 2 14:1.45:1.6`.
- Belum ada: `timing.js`, `overlay.html`, `make_audio.py`. `render.mjs`, `overlay.mjs`, `final.sh` disalin dan perlu disesuaikan.
