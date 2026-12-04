# Geng Taik: "Signal Masa Paling Salah" (Kitsui Belloss Fiber)

Spin-off Si Taiko dari video Geng Taik yang FYP. Si Taiko tunjuk tiga masa paling "best" untuk serang tuan dia:
LRT sesak, temuduga kerja, first date. Usus pekerja (watak video sabun usus) masuk tegur, bawa Belloss.
Si Taiko jadi baik dan janji datang ikut jadual, kat rumah.

- **Panjang:** 10 scene, lebih kurang 52 s mentah. Lepas buang ruang kosong kat hujung klip, jadi lebih kurang 45 s.
- **Nisbah:** 7 scene lawak, 3 scene usus + produk (macam video asal: lawak dulu, produk kat hujung).
- **Rujukan watak:** `refs/taiko_badan.jpg`, `refs/taiko_muka.jpg`, `refs/usus_pekerja.jpg` (diambil dari video lama kau,
  frame tanpa caption). Gambar kotak Belloss: guna gambar produk asli kau.

## Skrip ringkas

| # | Saat | Siapa / tempat | Dialog | Caption (masa edit) |
|---|---|---|---|---|
| 1 | 6 | Si Taiko, dalam usus | "Aku si Taiko! Hari ni aku tunjuk masa paling best… nak serang tuan aku!" | AKU SI **TAIKO** |
| 2 | 4 | Tuan dalam LRT sesak | (tiada dialog, bunyi perut berkeroncong) | LRT sesak. **7 stesen lagi.** |
| 3 | 6 | Si Taiko + butang merah | "Tujuh stesen lagi? Hahaha! Ni lah masa paling sesuai!" | MASA PALING **SESUAI** |
| 4 | 4 | Tuan, temuduga kerja | Penemuduga: "Okay, ceritakan sikit tentang diri awak." | (ikut dialog) |
| 5 | 4 | Si Taiko tumbuk butang | "Temuduga? Senyum lah, boss! Aku tekan lagi kuat!" | AKU TEKAN **LAGI KUAT** |
| 6 | 4 | Tuan, first date | Awek: "Awak okay tak? Pucat semacam je." | (ikut dialog) |
| 7 | 4 | Si Taiko pecut | "First date? Aku pun nak join!" | AKU PUN NAK **JOIN** |
| 8 | 6 | Usus pekerja halang Taiko | "Cukup! Makan merapu, kurang serat, kurang air… usus pun kelam-kabut!" | USUS PUN **KELAM-KABUT** |
| 9 | 8 | Usus + kotak Belloss | "Kitsui Belloss Fiber, bantu sokong pencernaan lebih teratur. Bancuh ikut sukatan, minum air cukup." | KITSUI **BELLOSS FIBER** |
| 10 | 6 | Si Taiko versi baik | "Okay boss… lepas ni aku datang ikut jadual. Kat rumah." | IKUT **JADUAL** + butang Link |

**Caption TikTok cadangan:** `Korang pernah kena masa mana? 😭 LRT, temuduga ke date?`
(soalan ni untuk ajak orang komen)

## Langkah dalam Flow

1. **Buat 4 gambar watak dulu** (bahagian "Gambar" di bawah). Gambar A dan B pakai still dari `refs/` sebagai ingredient
   supaya Si Taiko dan Usus sama dengan video yang FYP dulu.
2. **Setiap scene:** guna *Ingredients to Video* dengan gambar watak yang disenaraikan, atau *Frames to Video* dengan
   gambar mula. Pilih tempoh (4/6/8 s) ikut jadual atas.
3. **Gen 2–3 kali setiap scene**, ambil yang mulut paling sync dan sebutan paling betul.
4. Scene 9 (kotak produk): Veo selalu rosakkan tulisan kecil pada kotak. Guna *Frames to Video* dengan Gambar C sebagai
   frame mula, dan jangan suruh kamera zoom dekat pada kotak.
5. Kalau Veo sebut "Belloss" pelik, gen semula. Atau dalam edit, aku boleh tutup dengan caption besar dan kotak produk.

---

## Gambar watak (Nano Banana / Imagen dalam Flow)

**Gambar A: Si Taiko (ingredient: `refs/taiko_badan.jpg` + `refs/taiko_muka.jpg`)**
```
The same character as the reference images: a huge, bulky, muscular cartoon monster made entirely of lumpy,
dark-brown clay-textured poop, no neck, a rough boulder-shaped head merged into a hulking bodybuilder torso,
thick arms with oversized fat-fingered hands, short stumpy legs, glowing fiery orange-yellow eyes under heavy
angry brows, wide mouth with big square white teeth. Full body, standing with fists clenched, facing camera,
inside a giant pink fleshy intestine tunnel with soft glossy ring-shaped folds. Pixar-style 3D render,
warm pink and orange rim light, vertical 9:16. No text.
```

**Gambar B: Tuan (watak manusia)**
```
A Malaysian man in his late 20s, Pixar-style 3D animated character, short neat black hair, light stubble,
friendly round face, light-blue long-sleeve office shirt with a dark-blue work lanyard, dark trousers.
Full body, neutral standing pose, plain light-grey studio background, soft lighting, vertical 9:16. No text.
```

**Gambar C: Usus pekerja pegang Belloss (ingredient: `refs/usus_pekerja.jpg` + gambar kotak Belloss asli)**
```
The intestine character from the reference image (a cute pink segmented intestine standing upright like a
little person, big cartoon eyes, wearing a white apron, white gloves and white sneakers) proudly holding the
product box from the reference image in both hands at chest height, box facing camera, label unchanged.
Inside a clean, glossy pink intestine tunnel, soft green and gold sparkles in the air. Pixar-style 3D render,
vertical 9:16. No other text.
```

**Gambar D: Si Taiko versi baik (ingredient: Gambar A)**
```
The same poop monster as the reference, but calm and polite: eyes no longer glowing, soft warm brown eyes,
gentle closed-mouth smile, wearing a tiny red bow tie, holding a small round silver alarm clock in one hand.
Standing in a clean, glossy pink intestine tunnel with soft sparkles. Pixar-style 3D render, vertical 9:16. No text.
```

---

## Prompt video (satu prompt setiap scene)

Setiap prompt dah lengkap sendiri. Tampal terus. Semua minta *tiada muzik, tiada subtitle* supaya senang edit.

### Scene 1: Hook (6 s) · ingredient: Gambar A
```
Vertical 9:16, Pixar-style 3D animated film. Inside a giant pink fleshy intestine tunnel with soft glossy
ring-shaped folds, warm pink and orange rim light, light haze. SI TAIKO, a huge muscular cartoon monster made
of lumpy dark-brown clay-textured poop with glowing fiery orange-yellow eyes, heavy angry brows and big square
white teeth, stomps toward the camera, stops in a close-up, and jabs a thick finger straight at the lens.
He speaks in Malay with a deep, booming, gravelly villain voice and a Malaysian accent:
"Aku si Taiko! Hari ni aku tunjuk masa paling best... nak serang tuan aku!"
He ends with an evil grin. Camera: slow push-in. Audio: heavy footsteps, low rumble. No music. No subtitles,
no on-screen text.
```

### Scene 2: LRT sesak (4 s) · ingredient: Gambar B
```
Vertical 9:16, Pixar-style 3D animated film. Inside a packed Malaysian LRT train carriage at rush hour,
commuters standing shoulder to shoulder, holding overhead straps, city skyline passing in the windows.
A Malaysian man in his late 20s in a light-blue office shirt and work lanyard stands squeezed in the middle,
holding a strap. Suddenly he freezes, his eyes go wide, a bead of sweat rolls down his face, and he slowly
presses his free hand to his belly. Camera: quick push-in to his face. Audio: train rattling, then a loud,
long, cartoonish stomach gurgle. No dialogue. No music. No subtitles, no on-screen text.
```

### Scene 3: Butang merah (6 s) · ingredient: Gambar A
```
Vertical 9:16, Pixar-style 3D animated film. Inside a giant pink fleshy intestine tunnel with glossy ring-shaped
folds. SI TAIKO, a huge muscular cartoon monster made of lumpy dark-brown clay-textured poop with glowing fiery
orange-yellow eyes and big square white teeth, stands beside a giant glowing red button on a fleshy pedestal.
He laughs and speaks in Malay with a deep, booming villain voice and a Malaysian accent:
"Tujuh stesen lagi? Hahaha! Ni lah masa paling sesuai!"
Then he slams his huge fist down on the red button. The tunnel walls shake and pulse with orange warning light.
Camera: low angle, small shake on impact. Audio: evil laugh, heavy button thud, deep rumble. No music.
No subtitles, no on-screen text.
```

### Scene 4: Temuduga (4 s) · ingredient: Gambar B
```
Vertical 9:16, Pixar-style 3D animated film. A bright modern office meeting room. A Malaysian man in his late
20s in a light-blue office shirt sits stiffly upright at a table, knees pressed together, forcing a polite
smile. Across the table, a friendly female interviewer in a hijab and blazer looks at her papers and says in
Malay, in a calm professional voice: "Okay, ceritakan sikit tentang diri awak."
As she speaks, his stomach makes a loud cartoonish gurgle; his smile freezes and his eye twitches.
Camera: medium shot on the man, slow push-in. No music. No subtitles, no on-screen text.
```

### Scene 5: Tekan lagi kuat (4 s) · ingredient: Gambar A
```
Vertical 9:16, Pixar-style 3D animated film. Inside a pink fleshy intestine tunnel. SI TAIKO, a huge muscular
cartoon monster made of lumpy dark-brown clay-textured poop with glowing fiery orange-yellow eyes, grins
wickedly and shouts in Malay with a deep, booming villain voice and a Malaysian accent:
"Temuduga? Senyum lah, boss! Aku tekan lagi kuat!"
He pounds a giant glowing red button twice with both fists; orange sparks fly and the walls rumble.
Camera: fast push-in. Audio: two heavy thuds, rumble. No music. No subtitles, no on-screen text.
```

### Scene 6: First date (4 s) · ingredient: Gambar B
```
Vertical 9:16, Pixar-style 3D animated film. A cosy candle-lit restaurant at night, warm bokeh lights.
A Malaysian man in his late 20s in a neat light-blue shirt sits across a small table from a pretty young
Malaysian woman in a pastel hijab. She tilts her head with concern and asks in Malay in a soft, sweet voice:
"Awak okay tak? Pucat semacam je."
His face is pale and slightly green; he nods too fast and gives a shaky thumbs-up while his stomach gurgles.
Camera: over-the-shoulder from her side onto his face. No music. No subtitles, no on-screen text.
```

### Scene 7: Nak join (4 s) · ingredient: Gambar A
```
Vertical 9:16, Pixar-style 3D animated film. Inside a long pink fleshy intestine tunnel. SI TAIKO, a huge
muscular cartoon monster made of lumpy dark-brown clay-textured poop with glowing fiery orange-yellow eyes,
crouches like a sprinter at a starting line, cracks his knuckles and shouts in Malay with a deep, booming
villain voice and a Malaysian accent: "First date? Aku pun nak join!"
Then he bolts forward at high speed straight past the camera, motion blur and wind streaks.
Audio: knuckle crack, whoosh. No music. No subtitles, no on-screen text.
```

### Scene 8: Usus tegur (6 s) · ingredient: Gambar A + `refs/usus_pekerja.jpg`
```
Vertical 9:16, Pixar-style 3D animated film. Inside a pink fleshy intestine tunnel. A cute pink segmented
intestine character standing upright like a little person, with big cartoon eyes, a white apron, white gloves
and white sneakers, jumps in front of the charging poop monster SI TAIKO (huge, muscular, lumpy dark-brown
clay-textured poop with glowing orange eyes), who skids to a stop in surprise. The intestine character puts
one hand on its hip, wags a finger and scolds in Malay with an energetic, slightly hoarse voice and a
Malaysian accent: "Cukup! Makan merapu, kurang serat, kurang air... usus pun kelam-kabut!"
Camera: medium two-shot. Audio: skid sound. No music. No subtitles, no on-screen text.
```

### Scene 9: Produk (8 s) · Frames to Video, frame mula: Gambar C
```
Vertical 9:16, Pixar-style 3D animated film. The cute pink intestine character in a white apron holds the
product box steady at chest height, box facing the camera, label unchanged and not distorted. A gentle swirl
of soft green and golden sparkles flows out around the box and through the glossy pink tunnel. The character
smiles proudly and says in Malay with an energetic, friendly voice and a Malaysian accent:
"Kitsui Belloss Fiber, bantu sokong pencernaan lebih teratur. Bancuh ikut sukatan, minum air cukup."
Camera: static, very slow push-in, never closer than waist level. Audio: soft sparkle chime. No music.
No subtitles, no extra on-screen text.
```

### Scene 10: Taiko ikut jadual (6 s) · ingredient: Gambar D
```
Vertical 9:16, Pixar-style 3D animated film. A clean, glossy pink intestine tunnel with soft sparkles.
The poop monster SI TAIKO, now calm and polite with soft warm brown eyes, a tiny red bow tie and a small
silver alarm clock in his hand, gives a sheepish smile and a small respectful bow. He says in Malay in a
deep but gentle, slightly embarrassed voice with a Malaysian accent:
"Okay boss... lepas ni aku datang ikut jadual. Kat rumah."
He taps the alarm clock and gives a thumbs-up. Camera: medium shot, slow push-in. Audio: small clock tick.
No music. No subtitles, no on-screen text.
```

---

## Peraturan claim (dah diikut dalam skrip)

- Ayat produk lembut sahaja: "bantu sokong pencernaan lebih teratur". Tiada "kurus", "detox", "buang toksin",
  "hentikan cirit-birit" atau janji hasil segera.
- Skrip sebut punca gaya hidup (makan merapu, kurang serat, kurang air) dan "bancuh ikut sukatan", bukan ganti nasihat doktor.
- Tiada harga, diskaun atau statistik. Kalau nak letak promo, ikut apa yang betul-betul ada kat kedai masa tu.

## Lepas siap gen

Upload 10 klip tu kat sini. Aku edit terus jadi MP4 1080×1920: potong ruang kosong, caption muncul ikut
setiap perkataan, kotak bunyi perut + SFX, muzik latar, butang Link kat hujung. Tak payah CapCut.
