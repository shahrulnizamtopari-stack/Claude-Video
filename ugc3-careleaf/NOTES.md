# Careleaf Beetroot Gummies — "UGC style 3" (spotlight + kinetic type)

Same takes and voice as `careleaf-gummies/` (UGC style 2), re-cut in a third look copied from a short reference
teaser the user sent (an editing-class promo reel): **style only, never its content**.
Output: `renders/ugc3_careleaf_full_v2.mp4` (36.6 s: 35.1 s of takes + 1.5 s freeze on the CTA). MP4s are git-ignored.

## Look
- Dark grade (contrast up, blacks down, saturation −0.22, vignette 0.55) + a soft top spotlight cone and lamp
  over every talking-head shot. B-roll gets a darker, cooler `broll` grade (vignette 0.72) and the same spinning plus signs,
  so it stays in the same world. Blur-to-sharp (backdrop-blur veil) on most cuts, but **frame 0 is sharp** with "Abang,"
  and the glass card already on screen (thumbnail). Footage blurs away into each black card.
- Frosted glass "ID badge" card (white notch pill on top) framing the man in the opening, the middle and the CTA.
  On the product turn (14.36 s) it shrinks into a small glass icon with a tick.
- Type in three tiers, each word at its spoken time:
  1. small line: Inter Tight Regular 400 (300 read too thin on a phone), 66 px, −0.05 em, strong soft shadow,
     letters assemble from scattered x offsets;
  2. middle line: **Great Vibes** script in lemon yellow `#F8F83C` (132 px) **inline** with light sans words
     ("*umur* baru", "nak *bangun* pun"), script written on left to right;
  3. giant word: Inter ExtraBold 800, −0.065 em, white→grey gradient, yellow punctuation; lands with blur + scale 1.28→1.
- "Swap" move (reference's price → value): the giant word changes on the beat ("5 minit" → "semput.", "kurang" → "lancar.",
  "5 biji" → "beetroot.").
- Accents: spinning yellow plus signs, white swooshes, cursor clicks, 5-square loading bar (opening) and a stamina meter
  (squares fill on "bantu / sokong / aliran / darah / dan"), hand-drawn yellow circle (product name), yellow strike
  through "blend", glowing streak + "dun" pulses when a line slides out, three outline bubbles at the end.
- Two full black re-hook cards with a dot grid and rotating arcs: "Tangan kaki pula selalu sejuk, **kebas.**" and the
  ingredients as glass chips ("L-Citrulline" *dengan* "Hawthorn").
- CTA: glass card returns, "Tekan *beg* **kuning.**" (giant turns white→yellow), glass icon with a yellow bag, cursor click.

## Sound
Synthesised kit in `tools/sfx.py` (all original). The reference has no music, but at 35 s SFX alone felt empty, so there is
a quiet dark bed (`bed.wav`: low A/E drone, breathing filter, soft 76 BPM sub pulse) that **drops out inside both black cards**
so they feel silent. Big sub impacts only on the six key words (30-an, semput, kebas, Beetroot, stamina, kuning: `KEY_HITS`);
every other giant word gets a soft `tap.wav`. Plus: thin 1 kHz tension tone under the opening and the ingredients card,
ticks, risers into big turns, whooshes on blur transitions, five "dun" pulses on slide-outs.

## Edit
| T (s) | Picture | Dialogue |
|---|---|---|
| 0.00–2.25 | th1 + glass card + loading bar + cursor | Abang, akak, umur baru 30-an, |
| 2.25–5.14 | B-roll bola, swap 5 minit → semput. | tapi main bola dengan anak, 5 minit je dah semput. |
| 5.14–6.12 | B-roll menguap | Petang sikit, |
| 6.12–8.41 | th1 B&W, streak exit | badan dah lembik, nak bangun pun malas. |
| 8.41–11.02 | black card 1 | Tangan kaki pula selalu sejuk, kebas. |
| 11.02–14.36 | th2 + glass card, swap kurang → lancar. | Ramai tak sedar, ni mungkin sebab aliran darah kurang lancar. |
| 14.36–17.39 | th2 lifts box, card → tick icon, product pyramid + circle | Sebab tu ramai amalkan Careleaf Beetroot Gummies ni. |
| 17.39–20.58 | th3, swap 5 biji → beetroot. | Dua biji gummy ni sama macam makan lima biji beetroot. |
| 20.58–21.97 | blender B&W, strike through "blend" | Tak payah blend juice lagi. |
| 21.97–23.95 | black card 2, ingredient chips | Ada L-Citrulline dengan Hawthorn, |
| 23.95–26.50 | th3 + stamina meter | bantu sokong aliran darah dan stamina. |
| 26.50–33.40 | th4: sedap, / glass pills Zero sugar + Halal / sehari. / jimat. + tiles 1 2 3 | Rasa peach, sedap, zero sugar, halal. Kunyah dua biji je sehari. Tengah promo sekarang, ambil 3 kotak lagi jimat. |
| 33.40–36.60 | th4 + glass card + big bag icon + click, freeze from 35.10 (`th4_hold`) | Tekan beg kuning. |

- Dialogue, health wording and spellings as in `careleaf-gummies/NOTES.md` ("Hawthorn" is still a best guess).
- No price, discount or claims added on screen.

## Rebuild
```bash
tools/import_footage.sh <folder with the 8 original uploads>
python3 tools/sfx.py && python3 tools/build.py && npx hyperframes check
npx hyperframes render --quality draft -o renders/ugc3_careleaf_full.mp4      # preview; scale to 540x960 with ffmpeg
```
Fonts (OFL, from Fontsource): Inter 800, Inter Tight 300, Great Vibes 400, in `assets/fonts/`.
