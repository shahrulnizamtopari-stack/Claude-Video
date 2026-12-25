# "Sabah: apa kes?" (berita 25 Dis 2026, final)

Style PETA (glob satelit), 53.4 s. Susulan berita kepada `sabah-video/` (2 Dis 2026, sejarah penuh). VO: rakaman pengguna, tidak dilajukan.

## VO

> Hari ini, Malaysia tolak tuntutan Filipina ke atas Sabah. Kata Wisma Putra, status Sabah sudah muktamad. Apa kes sebenarnya?
> 8 Disember, tentera tahan tujuh lelaki Filipina di Lahad Datu. Dua daripadanya anggota polis. Dalam bot, ada senjata api. 17 Disember, mereka dipenjara 15 tahun.
> 6 hari lepas tu, Manila bersuara. Katanya, tuntutan ke atas sebahagian Sabah tak pernah digugurkan.
> Hari ini, Wisma Putra jawab. Penguatkuasaan undang-undang di Sabah, hak Malaysia semata-mata.
> Tuntutan ini sebenarnya lama. Puncanya, perjanjian 1878 dengan Sultan Sulu. Filipina kata sewa, Malaysia kata serahan.
> Tapi tahun 1963, pasukan PBB dapati majoriti rakyat Sabah mahu sertai Malaysia. Orang Sabah, apa kata korang?

## Fakta

| Dakwaan | Status | Sumber |
|---|---|---|
| Wisma Putra 25 Dis: "Status Sabah sudah muktamad" / "Penguatkuasaan undang-undang Malaysia di Sabah adalah hak berdaulat Malaysia semata-mata" | ✅ petikan | RTM/Bernama; FMT |
| 8 Dis: TDM tahan 7 lelaki, termasuk 2 polis, Tanjung Batu, Lahad Datu | ✅ | FMT 25 Dis, The Star 24 Dis |
| Senjata termasuk pelancar bom tangan | ⚠️ satu sumber, ditanda (FMT) | FMT |
| 17 Dis: mengaku salah, 15 tahun seorang, Mahkamah Sesyen Lahad Datu | ✅ | The Star, FMT |
| Mereka mendakwa hanyut | ✅ tak masuk VO | The Star |
| DFA 23 Dis: "certain parts of North Borneo (Sabah)", tak pernah digugurkan | ✅ petikan | Philstar 25 Dis |
| DFA mengaitkan kenyataan dengan kes | ❌ jangan sebut "sebab"; hanya "6 hari lepas tu" | Philstar, The Star |
| 1878, sewa lwn serahan | ✅ | Wikipedia (North Borneo dispute) |
| 1963: misi PBB dapati majoriti mahu Malaysia | ✅ | arkib DFAT Australia; Cambridge |

Imej 1878 (`assets/archive/grant1878.jpg`) ialah surat Sultan Sulu melantik Overbeck pada 22 Jan 1878, BUKAN teks perjanjian pajakan; dilabel begitu.
Kawasan berjalur di Sabah ialah ilustrasi: kenyataan DFA tak beri garis sempadan.

## Bina semula

`python3 tools/build_story.py && python3 tools/make_sfx.py && python3 tools/make_music.py`, `node tools/final.cjs out.mp4 t0 t1 30`
(tiga bahagian serentak), concat, `tools/remix_music.sh clean.mp4 out.mp4 53.4`.
