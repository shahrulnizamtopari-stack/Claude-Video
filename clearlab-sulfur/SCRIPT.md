# ClearLab Sulfur Mite Removal: skrip + prompt Flow (UGC style 2 / PUNCH)

Angle **A "hama halus"**, watak lelaki 30-an, 4 × 10 s A-roll + 6 B-roll. Gambar produk sebenar:
`assets/img/product_ref.jpg` (guna sebagai rujukan / "ingredient" dalam Flow untuk setiap shot yang ada botol).

Klaim ikut label sahaja: "Removing mites", "Oil control", "Relieve itching" (ikon kecil, tulisan kabur: semak).
Tiada "rawat kudis / sembuh jerawat", tiada harga, tiada "stok terhad".

## Dialog (±24 patah perkataan setiap 10 s)

| Part | Babak | Dialog | Rancangan edit PUNCH |
|---|---|---|---|
| 1 | Hook + takut (tangan kosong) | "Korang tahu tak, kat kulit kita ni ada hama halus yang mata kasar tak nampak? Badan selalu gatal, berminyak, naik bintik kecil?" | Kapsyen dari frame 0, **HAMA HALUS** lime. "gatal / berminyak / bintik kecil" = B-roll garu **hitam-putih**, kad putih bertindan dengan titik merah, kata kunci merah. Light leak oren keluar. |
| 2 | Punca + produk | "Peluh, minyak, sel kulit mati terperangkap, itu yang hama suka. Sabun biasa kadang tak cukup. Sebab tu ramai dah tukar ke ClearLab Sulfur ni." | Punch-in tiap frasa. "Sabun biasa" = B-roll sabun buku B&W + **X merah**. "ClearLab Sulfur" = reveal kad produk atas kertas putih→lime + sparkle. |
| 3 | 3-dalam-1 + cara guna | "Sabun sulfur, tiga dalam satu. Bantu bersihkan hama, kawal minyak, kurangkan rasa gatal. Pam sikit, buih lembut, bilas. Kulit rasa segar." | Jubin lime **1 2 3** bertukar jadi BERSIH HAMA / KAWAL MINYAK / KURANG GATAL. "Pam sikit, buih, bilas" = 3 B-roll laju (pam, buih, bilas). |
| 4 | Amaran + CTA | "Guna masa mandi macam sabun biasa. Kulit sensitif, cuba sikit dulu, elak kena mata. Nak cuba? Tekan beg kuning kat bawah ni." | Amaran sebagai kapsyen biasa (bukan grafik besar). Kad CTA putih "TEKAN / BEG KUNING", freeze frame akhir ≥ 1.5 s. |

Sebutan: dalam prompt ditulis "Clear Lab" supaya Veo sebut dua perkataan; kapsyen tetap "ClearLab".

---

## Teks setting (sama dalam semua prompt)

```
SETTING: a small, real Malaysian home bathroom at night. Behind him a bare grey cement wall with a rough,
uneven plastered texture, slightly darker toward the top of the frame. Bottom right, out of focus: dark grey
floor tiles, a white tiled ledge and a blue towel hanging on a hook. One warm ceiling bulb above and slightly in
front of him, soft falloff, gentle shadows, a little moody but his face is clearly lit. Shot on a smartphone
front camera held at chest height by the subject (selfie UGC style), vertical 9:16, natural skin texture,
realistic, no filters, no on-screen text, no subtitles, no music.
```

## Watak (sama dalam semua prompt)

```
CHARACTER: a Malaysian Malay man in his mid-30s, short neat black hair, light stubble, warm brown skin,
friendly but serious "let me tell you something" expression, wearing a plain charcoal-grey crew-neck t-shirt.
He talks straight to the camera like he is sharing a tip with a friend, casual Malaysian Malay accent,
natural pace, clear diction.
```

## Prompt gambar start-frame

**SF-1: tak pegang produk** (untuk Part 1)
```
Vertical 9:16 photo. [CHARACTER] [SETTING] He faces the camera, framed from mid-chest up, head in the upper
middle of the frame with clear dark wall space above his head. His right hand is lightly scratching his left
forearm, which is raised into the lower part of the frame. Mouth slightly open as if about to speak.
Photorealistic smartphone photo.
```

**SF-2: pegang produk** (untuk Part 2–4; lampirkan `product_ref.jpg`)
```
Vertical 9:16 photo. [CHARACTER] [SETTING] He holds the product from the reference image in his right hand at
left-chest height, label facing the camera, bottle upright and fully visible, not covering his face: a 300 ml
rectangular bright yellow plastic bottle with rounded corners and a white pump dispenser, with an orange front
label. Keep the bottle exactly as in the reference image, do not invent new text or logos. Framed from
mid-chest up, clear dark wall space above his head. Photorealistic smartphone photo.
```

## Prompt video A-roll (Flow, 10 s, image → video)

**Part 1** (start frame SF-1)
```
[CHARACTER] [SETTING]
ACTION: He stops scratching his forearm, looks into the camera with a slightly worried, curious face, leans in a
little on "mata kasar tak nampak", then counts on his fingers on "gatal, berminyak, naik bintik kecil". Small
natural handheld movement. No product in frame.
DIALOGUE (Malay, Malaysian accent, about 10 seconds):
"Korang tahu tak, kat kulit kita ni ada hama halus yang mata kasar tak nampak? Badan selalu gatal, berminyak,
naik bintik kecil?"
```

**Part 2** (start frame SF-2)
```
[CHARACTER] [SETTING]
ACTION: He holds the yellow pump bottle low at first while explaining, shakes his head slightly on "sabun biasa
kadang tak cukup", then lifts the bottle up to left-chest height, label to camera, on "Clear Lab Sulfur ni" and
holds it still for the last second. The bottle stays exactly as in the reference image.
DIALOGUE (Malay, Malaysian accent, about 10 seconds):
"Peluh, minyak, sel kulit mati terperangkap, itu yang hama suka. Sabun biasa kadang tak cukup. Sebab tu ramai
dah tukar ke Clear Lab Sulfur ni."
```

**Part 3** (start frame SF-2)
```
[CHARACTER] [SETTING]
ACTION: Holding the yellow pump bottle at left-chest height, label to camera, he raises his free hand and counts
one, two, three fingers on "bersihkan hama, kawal minyak, kurangkan rasa gatal", then mimes pressing the pump
on "pam sikit" without dispensing, and gives a satisfied nod on "kulit rasa segar". Bottle stays still and
readable, never covers his face.
DIALOGUE (Malay, Malaysian accent, about 10 seconds):
"Sabun sulfur, tiga dalam satu. Bantu bersihkan hama, kawal minyak, kurangkan rasa gatal. Pam sikit, buih
lembut, bilas. Kulit rasa segar."
```

**Part 4** (start frame SF-2)
```
[CHARACTER] [SETTING]
ACTION: Holding the yellow pump bottle at left-chest height, he speaks calmly, raises a cautionary finger on
"kulit sensitif, cuba sikit dulu", then smiles and points down toward the bottom of the screen on "tekan beg
kuning kat bawah ni" and holds the pointing pose still until the end of the clip.
DIALOGUE (Malay, Malaysian accent, about 9 seconds, then 1 second of silence holding the pose):
"Guna masa mandi macam sabun biasa. Kulit sensitif, cuba sikit dulu, elak kena mata. Nak cuba? Tekan beg
kuning kat bawah ni."
```

## Prompt B-roll (tiada dialog, 8–10 s, tanpa muzik)

Tambah pada setiap satu: `Vertical 9:16, realistic smartphone footage, warm dim bathroom light, no on-screen
text, no subtitles, no music, natural ambient sound only.`

**BR-1 garu** (jadi hitam-putih masa edit, untuk "gatal, berminyak, bintik")
```
Close-up of a Malaysian man in a charcoal-grey t-shirt scratching his upper arm and the back of his neck with
irritation, slightly sweaty skin, in a small bathroom with a grey cement wall. Slow handheld push-in.
```

**BR-2 sabun buku** (untuk X merah pada "sabun biasa")
```
A plain unbranded white bar of soap sitting in a simple plastic soap dish on a wet bathroom ledge, grey cement
wall behind, a few water drops. Static shot with a very slow push-in. No logos, no text on the soap.
```

**BR-3 pam** (lampir `product_ref.jpg`)
```
Close-up of a man's hand pressing the white pump of the yellow bottle from the reference image, dispensing a
small amount of translucent pale golden liquid soap onto his open palm. The bottle keeps exactly its reference
look, label partly visible, no new text. Grey cement wall behind, soft warm light.
```

**BR-4 buih**
```
Close-up of a man lathering liquid soap on his forearm and shoulder in a shower, rich soft white foam, warm
light, water droplets, grey tiled wall. Gentle slow motion feel.
```

**BR-5 bilas**
```
Close-up of shower water rinsing foam off a man's shoulder and upper arm, clean fresh-looking skin, water
droplets catching warm light, grey tiles behind.
```

**BR-6 botol atas rak** (lampir `product_ref.jpg`; untuk reveal kad produk)
```
The yellow pump bottle from the reference image standing alone on a wet white tiled bathroom ledge, a little
steam drifting past, grey cement wall softly out of focus behind it, warm light. Very slow orbit of about
10 degrees. The bottle keeps exactly its reference look, label facing camera, no new text.
```

---

## Nota
- Warna cecair sabun ditulis "pale golden" ikut titisan pada label; tukar kalau warna sebenar lain.
- Kalau Veo sebut "Clear Lab" pelik, aku betulkan dalam kapsyen; suara tak diubah.
- Tulisan label pada botol AI selalu kabur: edit takkan zoom pada label, dan kad reveal boleh guna gambar sebenar.
- Hantar 4 A-roll + B-roll (yang mana ada), aku terus edit ke MP4 dalam style PUNCH (rujukan `careleaf-gummies/`).
