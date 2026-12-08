# ClearLab Sulfur Mite Removal: TikTok affiliate edit, "PUNCH" style (UGC style 2)

Output: `renders/clearlab_sulfur_punch_master.mp4` (1080×1920, 30 fps, 31.6 s) and `renders/clearlab_sulfur_punch.mp4`
(upload copy). MP4s are git-ignored. Rebuild: `tools/import_footage.sh <uploads>`, `python3 tools/edl.py`,
`python3 tools/music.py`, `python3 tools/build.py`, `npx --yes hyperframes@0.9.44 render -q delivery -o renders/…`.
Copied from `careleaf-gummies/`. Script and Flow prompts: `SCRIPT.md` (angle A "hama halus").

## Footage (Flow / Veo)
- `th1_hook` (Part 1, 7.9 s, no product), `thA` (Part 2, lifts the bottle at ~7 s), `thC` (Part 3), `thB` (Part 4).
  Talking heads were generated in a living room, not the bathroom in the prompts; B-roll is in a bathroom. Works fine.
- B-roll (4 s each): `br_garu`, `br_sabun`, `br_pam`, `br_buih`, `br_bilas`, `br_botol`.
- `thB_hold` = thB + 1.2 s freeze so the CTA holds 1.6 s after the last word.

## Edit
| T (s) | Picture | Dialogue |
|---|---|---|
| 0.00–3.96 | th1, punch on HAMA HALUS and TAK NAMPAK; KORANG TAHU TAK on from frame 0 | Korang tahu tak, kat kulit kita ni ada hama halus yang mata kasar tak nampak? |
| 3.96–6.95 | br_garu **B&W**, white cards GATAL / BERMINYAK / NAIK BINTIK KECIL → light leak | Badan selalu gatal, berminyak, naik bintik kecil? |
| 6.95–9.80 | thA, cards PELUH / MINYAK / SEL KULIT MATI, punch on TERPERANGKAP (red) | Peluh, minyak, sel kulit mati terperangkap. |
| 9.80–10.78 | thA punch | Itu yang hama suka. |
| 10.78–12.24 | br_sabun **B&W** + red X → light leak | Sabun biasa kadang tak cukup. |
| 12.24–13.75 | thA lifts the bottle (caption in left column) | Sebab tu ramai dah tukar ke |
| 13.75–14.86 | br_botol as a card on white→lime paper, sparkle | ClearLab Sulfur ni. |
| 14.86–16.83 | thC, punches on SULFUR and 3 DALAM 1 | Sabun sulfur, 3 dalam 1. |
| 16.83–19.92 | thC + lime tiles 1-2-3 (right column) → BERSIHKAN HAMA / KAWAL MINYAK / KURANG GATAL | Bantu bersihkan hama, kawal minyak, kurangkan rasa gatal. |
| 19.92–22.03 | br_pam / br_buih / br_bilas with step badges 1 2 3 | Pam sikit, buih lembut, bilas. |
| 22.03–22.99 | thC smile, punch on SEGAR | Kulit rasa segar. |
| 22.99–24.12 | br_buih (start of clip) | Guna masa mandi |
| 24.12–28.65 | thB, punch-in per phrase, captions in the right column | macam sabun biasa. Kulit sensitif, cuba sikit dulu, elak kena mata. Nak cuba? |
| 28.65–31.60 | thB_hold (pointing down) + CTA card right of the bottle | Tekan beg kuning kat bawah ni. |

- Pauses cut (≈38 s of takes → 30.0 s voice + 1.6 s CTA hold). No line changed or added.
- When he holds the bottle, captions go to a side column (`SIDE` in build.py: "l" / "r") so they never cover the
  pack's name. The tiles and the CTA card sit right of the bottle for the same reason.
- Word fixes: "clear lab" → ClearLab, "Salfa"/"sulfer" → sulfur, "pem" → Pam. "satu" shown as "1" in 3 DALAM 1 (as on
  the pack, "Three In One"). Lines in thB checked with a second model (large-v3-turbo): "Guna … macam … kat bawah ni".
- Claims on screen are only the three from the label icons (removing mites, oil control, relieve itching) and only
  where spoken. No price, discount or scarcity. The pack's small print is never zoomed onto.
- Music: synthesised 112 BPM groove (`tools/music.py`), ducks under both B&W beats. SFX: bundled + synthesised only.
