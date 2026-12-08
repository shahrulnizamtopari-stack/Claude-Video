# ClearLab Sulfur version B: "hama merayap waktu malam", PUNCH style (UGC style 2)

Output: `renders/clearlab_sulfur_b_punch_master.mp4` (1080×1920, 30 fps, 29.95 s) and
`renders/clearlab_sulfur_b_punch.mp4` (upload copy). MP4s are git-ignored. Rebuild: `tools/import_footage.sh <uploads>`
(also copies the shared B-roll pam/buih/botol from `../clearlab-sulfur/`), `python3 tools/edl.py`,
`python3 tools/music.py`, `python3 tools/build.py`, `npx --yes hyperframes@0.9.44 render -q delivery -o renders/…`.
Copied from `../clearlab-sulfur/` (version A). Script and Flow prompts: `SCRIPT.md`.

## Footage (Flow / Veo)
- `th1` (Part 1, no product), `thY` (Part 2, lifts the bottle at ~7 s), `thX` (Part 3), `th4` (Part 4, 8 s).
  `th4_hold` = th4 + 1.0 s freeze so the CTA holds 1.6 s after the last word.
- Mite B-roll (4 s each): `br_mite` (microscope, mite crawling out of a pore), `br_folikel` (follicle cross-section),
  `br_tidur` (sleeping, push-in to the cheek), `br_pori` (oily pores macro).
- Shared with A: `br_pam`, `br_buih`, `br_botol`.

## Edit
| T (s) | Picture | Dialogue |
|---|---|---|
| 0.00–0.49 | br_mite (frame 0 = thumbnail) + TAHU TAK? + ILUSTRASI tag | Tahu tak? |
| 0.49–1.86 | br_tidur push-in | Malam masa korang tidur, |
| 1.86–3.10 | th1, punch on HAMA HALUS | ada hama halus |
| 3.10–4.38 | br_mite + ILUSTRASI, red MERAYAP KELUAR, crawl SFX | merayap keluar kat kulit korang? |
| 4.38–5.64 | br_pori | Dia makan minyak kulit, |
| 5.64–7.08 | th1 points at his nose → br_folikel + ILUSTRASI | duduk dalam liang roma. |
| 7.08–8.70 | thY **B&W**, red ORANG DEWASA → light leak | Hampir semua orang dewasa ada. |
| 8.70–10.79 | thY + cards KULIT BERMINYAK / PELUH TAK CUCI BERSIH | Kulit berminyak, peluh tak cuci bersih, |
| 10.79–11.86 | thY grimace, punch on HAMA SUKA | itu yang hama suka. |
| 11.86–13.28 | thY lifts the bottle (caption left column) | Sebab tu ramai tukar ke |
| 13.28–14.40 | br_botol card on white→lime paper | ClearLab Sulfur ni. |
| 14.40–16.29 | thX, punches on SULFUR and 3 DALAM 1 | Sabun sulfur, 3 dalam 1. |
| 16.29–19.38 | thX + lime tiles 1-2-3 (left column) | Bantu bersihkan hama, kawal minyak, kurangkan rasa gatal. |
| 19.38–21.18 | br_pam, br_buih | Guna masa mandi, buih lembut, |
| 21.18–22.15 | thX smile, punch on SEGAR | kulit rasa segar. |
| 22.15–25.60 | th4, captions on the side away from the bottle | Kulit sensitif, cuba sikit dulu, elak kena mata. Jangan bagi hama |
| 25.60–27.01 | br_mite + ILUSTRASI + red X on "sangat" | selesa sangat kat kulit korang. |
| 27.01–29.95 | th4_hold (pointing down) + CTA card | Tekan beg kuning kat bawah ni. |

- Pauses cut (≈38 s of takes → 28.3 s voice + 1.6 s CTA hold). No line changed or added.
- Every AI mite / follicle shot carries an ILUSTRASI tag. The skin macro (`br_pori`) and the sleeping shot are not
  medical claims and carry no tag. No "soap in → mites die" shot.
- Facts as spoken only: mites live in pores, eat skin oil, come out at night, most adults have them. No numbers on
  screen beyond "3 DALAM 1" (from the pack).
- th4 has a small yellow bag icon that Veo drew near the bottom (≈ y 1610–1775) from 5 s on. It sits under the
  TikTok caption area and reads as the basket he points at, so it was left in.
- Sound: synthesised `sfx_crawl.wav` (wet skitter, `tools/music.py`) on every mite shot; music a little lower under
  the hook, ducked under the B&W beat.
