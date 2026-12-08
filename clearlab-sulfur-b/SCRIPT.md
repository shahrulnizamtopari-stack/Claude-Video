# ClearLab Sulfur: Versi B "balik kerja berpeluh" (UGC style 2 / PUNCH)

Angle **B**: orang kerja luar, balik rumah badan melekit dan gatal. Watak sama macam versi A (lelaki 30-an), tapi
baru balik kerja. Gambar produk: `../clearlab-sulfur/assets/img/product_ref.jpg`.

**B-roll versi A boleh guna semula:** sabun buku (X merah), pam, buih, bilas, botol atas rak. Kena generate baru:
4 A-roll + 3 B-roll sahaja (BR-B1 hingga BR-B3 di bawah).

Klaim ikut label sahaja: bersihkan hama, kawal minyak, kurangkan gatal, 300 ml. Tiada "rawat jerawat belakang",
tiada harga, tiada "stok terhad".

## Dialog (±23 patah perkataan setiap 10 s)

| Part | Babak | Dialog | Rancangan edit PUNCH |
|---|---|---|---|
| 1 | Hook (tangan kosong, baju kerja) | "Abang-abang kerja luar, balik je badan melekit, gatal, belakang naik bintik kecil? Panas, berpeluh seharian, memang kulit tak selesa." | Kapsyen dari frame 0 "KERJA LUAR?". "melekit, gatal, bintik" = B-roll **hitam-putih** pekerja berpeluh bawah panas + kad putih titik merah. "Tak selesa" kata kunci merah, light leak oren keluar. |
| 2 | Punca + produk | "Peluh dengan minyak lama melekat, hama pun suka. Sabun biasa kadang rasa tak cukup bersih. Sebab tu ramai tukar ClearLab Sulfur ni." | Kad PELUH / MINYAK. "Sabun biasa" = B-roll sabun buku (dari versi A) B&W + X merah. "ClearLab Sulfur" = kad produk atas kertas putih→lime. |
| 3 | 3-dalam-1 + rasa lepas mandi | "Sabun sulfur, tiga dalam satu. Bantu bersihkan hama, kawal minyak, kurangkan rasa gatal. Lepas mandi, kulit rasa bersih, tak melekit." | Jubin lime 1-2-3 (macam versi A). "Lepas mandi" = B-roll bilas (versi A) + B-roll pakai baju bersih, senyum (baru). |
| 4 | 300 ml + amaran + CTA | "Botol besar, tiga ratus ml. Kulit sensitif, cuba sikit dulu. Nak badan rasa segar lepas kerja? Tekan beg kuning kat bawah ni." | Jubin lime "300 ML" (dari label). Amaran sebagai kapsyen biasa. Kad CTA, freeze frame akhir ≥ 1.5 s. |

Sebutan: dalam prompt ditulis "Clear Lab" dan "tiga ratus em el" supaya Veo sebut betul; kapsyen tetap "ClearLab", "300 ML".

---

## Teks setting (sama dalam semua prompt A-roll)

Talking head versi A keluar dalam ruang tamu (langsir krim, cahaya siang lembut), jadi versi B ikut setting yang sama
supaya dua video nampak satu siri.

```
SETTING: a Malaysian home living room in the late afternoon, soft warm window light from the side, a beige wall
and cream curtains softly out of focus behind him, a wooden shelf blurred in the background. Shot on a
smartphone front camera held at chest height by the subject (selfie UGC style), vertical 9:16, natural skin
texture, realistic, no filters, no on-screen text, no subtitles, no music.
```

## Watak (sama dalam semua prompt)

```
CHARACTER: a Malaysian Malay man in his mid-30s, short neat black hair, light stubble, warm brown skin, just back
home from outdoor work: wearing a navy-blue work polo shirt with light sweat patches at the collar and chest, a
slight sheen of sweat on his forehead and neck. He talks straight to the camera like he is sharing a tip with a
friend, casual Malaysian Malay accent, natural pace, clear diction.
```

## Prompt gambar start-frame

**SF-1: tak pegang produk** (untuk Part 1)
```
Vertical 9:16 photo. [CHARACTER] [SETTING] He faces the camera, framed from mid-chest up, tugging the collar of
his sweaty polo shirt away from his neck with one hand, tired but friendly expression, mouth slightly open as
if about to speak. Photorealistic smartphone photo.
```

**SF-2: pegang produk** (untuk Part 2–4; lampirkan `product_ref.jpg`)
```
Vertical 9:16 photo. [CHARACTER] [SETTING] He holds the product from the reference image in one hand at chest
height, to one side of his body, label facing the camera, bottle upright and fully visible, not covering his
face: a 300 ml rectangular bright yellow plastic bottle with rounded corners and a white pump dispenser, with an
orange front label. Keep the bottle exactly as in the reference image, do not invent new text or logos. Framed
from mid-chest up. Photorealistic smartphone photo.
```

## Prompt video A-roll (Flow, 10 s, image → video)

**Part 1** (start frame SF-1)
```
[CHARACTER] [SETTING]
ACTION: He lets go of his collar, wipes a bit of sweat from his neck, looks into the camera with a knowing,
slightly tired face, scratches his shoulder briefly on "gatal", then shakes his head on "memang kulit tak
selesa". Small natural handheld movement. No product in frame.
DIALOGUE (Malay, Malaysian accent, about 10 seconds):
"Abang-abang kerja luar, balik je badan melekit, gatal, belakang naik bintik kecil? Panas, berpeluh seharian,
memang kulit tak selesa."
```

**Part 2** (start frame SF-2)
```
[CHARACTER] [SETTING]
ACTION: He holds the yellow pump bottle low at first while explaining, shakes his head slightly on "sabun biasa
kadang rasa tak cukup bersih", then lifts the bottle up to chest height, label to camera, on "Clear Lab Sulfur
ni" and holds it still for the last second. The bottle stays exactly as in the reference image.
DIALOGUE (Malay, Malaysian accent, about 10 seconds):
"Peluh dengan minyak lama melekat, hama pun suka. Sabun biasa kadang rasa tak cukup bersih. Sebab tu ramai
tukar Clear Lab Sulfur ni."
```

**Part 3** (start frame SF-2)
```
[CHARACTER] [SETTING]
ACTION: Holding the yellow pump bottle at chest height to one side, label to camera, he raises his free hand and
counts one, two, three fingers on "bersihkan hama, kawal minyak, kurangkan rasa gatal", then relaxes, smiles
and nods on "kulit rasa bersih, tak melekit". Bottle stays still and readable, never covers his face.
DIALOGUE (Malay, Malaysian accent, about 10 seconds):
"Sabun sulfur, tiga dalam satu. Bantu bersihkan hama, kawal minyak, kurangkan rasa gatal. Lepas mandi, kulit
rasa bersih, tak melekit."
```

**Part 4** (start frame SF-2)
```
[CHARACTER] [SETTING]
ACTION: He lifts the bottle slightly to show its size on "botol besar", raises a cautionary finger on "kulit
sensitif, cuba sikit dulu", then smiles and points down toward the bottom of the screen on "tekan beg kuning
kat bawah ni" and holds the pointing pose still until the end of the clip.
DIALOGUE (Malay, Malaysian accent, about 9 seconds, then 1 second of silence holding the pose):
"Botol besar, tiga ratus em el. Kulit sensitif, cuba sikit dulu. Nak badan rasa segar lepas kerja? Tekan beg
kuning kat bawah ni."
```

## Prompt B-roll baru (tiada dialog, 4–8 s, tanpa muzik)

Tambah pada setiap satu: `Vertical 9:16, realistic smartphone footage, no on-screen text, no subtitles, no music,
natural ambient sound only.`

**BR-B1 kerja bawah panas** (jadi hitam-putih masa edit, untuk "melekit, gatal, bintik")
```
The same Malaysian man in a navy-blue work polo shirt and a safety helmet working outdoors at a building site
under harsh midday sun, sweat running down his temple and neck, he wipes his forehead with the back of his
wrist and squints. Handheld medium close-up, hot hazy light.
```

**BR-B2 garu belakang** (lepas balik kerja)
```
The same man, back home, standing in a dim corridor in his sweaty navy polo shirt, reaching over his shoulder to
scratch his upper back through the shirt with an uncomfortable face. Medium shot from slightly behind and to
the side, warm evening light.
```

**BR-B3 lepas mandi, segar**
```
The same man, freshly showered, damp hair, wearing a clean plain white t-shirt, pulling the t-shirt down over
his chest and smiling with relief, then rolling his shoulders relaxed, in a bright bedroom with soft morning-
like window light. Medium close-up.
```

**Guna semula dari versi A:** `br_sabun` (sabun buku), `br_pam`, `br_buih`, `br_bilas`, `br_botol`.

---

## Nota
- Kalau Veo sebut "tiga ratus em el" pelik, boleh tukar ke "botol besar, tiga ratus mililiter".
- Tulisan label botol AI selalu kabur: edit takkan zoom pada label.
- Hantar 4 A-roll + 3 B-roll baru, aku terus edit ke MP4 dalam style PUNCH (B-roll lama dah ada dalam projek A).
