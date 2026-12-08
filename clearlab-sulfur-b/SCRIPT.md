# ClearLab Sulfur: Versi B "hama merayap waktu malam" (UGC style 2 / PUNCH)

Angle **hama**, tapi lebih geli dari versi A: B-roll mikroskop hama keluar dari liang roma. Watak sama (lelaki 30-an).
Gambar produk: `../clearlab-sulfur/assets/img/product_ref.jpg`.

**Fakta yang dipakai (hama Demodex):** hidup dalam liang roma / folikel rambut, makan minyak kulit (sebum), keluar
merayap atas kulit waktu malam, saiz ±0.3 mm (tak nampak dengan mata kasar). Kajian jumpa DNA Demodex pada
hampir semua orang dewasa yang diuji. Skrip tak kata hama "punca" jerawat atau penyakit.

**Peraturan B-roll hama:** semua shot mikroskop/CGI diberi tag **"ILUSTRASI"** masa edit, pendek (≤ 1.5 s setiap satu),
dan tak pernah tunjuk "sabun masuk → hama terus mati". Hama tak ditunjuk sebesar semut atas kulit biasa; semua
dalam rupa mikroskop.

**B-roll versi A boleh guna semula:** pam, buih, bilas, botol atas rak.

## Dialog (±23 patah perkataan setiap 10 s)

| Part | Babak | Dialog | Rancangan edit PUNCH |
|---|---|---|---|
| 1 | Hook geli (tangan kosong) | "Tahu tak, malam masa korang tidur, ada hama halus merayap keluar kat kulit korang? Dia makan minyak kulit, duduk dalam liang roma." | Frame 0 = B-roll mikroskop hama (paling geli) + "TAHU TAK?". "Malam masa korang tidur" = B-roll tidur, tolak masuk ke pipi. "Merayap keluar" = mikroskop, kata kunci merah, bunyi merayap. "Liang roma" = shot folikel. Tag ILUSTRASI + bingkai mikroskop. |
| 2 | Semua orang ada + produk | "Hampir semua orang dewasa ada. Kulit berminyak, peluh tak cuci bersih, itu yang hama suka. Sebab tu ramai tukar ke ClearLab Sulfur ni." | Muka dia **hitam-putih** + kata merah "SEMUA ORANG". Jubin lime "0.3 MM". Kad BERMINYAK / PELUH. Light leak ke kad produk atas kertas putih→lime. |
| 3 | 3-dalam-1 + cara guna | "Sabun sulfur, tiga dalam satu. Bantu bersihkan hama, kawal minyak, kurangkan rasa gatal. Guna masa mandi, buih lembut, kulit rasa segar." | Jubin 1-2-3 → BERSIHKAN HAMA / KAWAL MINYAK / KURANG GATAL. "Guna masa mandi, buih" = B-roll pam/buih/bilas versi A. |
| 4 | Amaran + CTA lucu | "Kulit sensitif, cuba sikit dulu, elak kena mata. Jangan bagi hama selesa sangat kat kulit korang. Tekan beg kuning kat bawah ni." | Amaran sebagai kapsyen biasa. "Jangan bagi hama selesa" = shot mikroskop pendek + X merah. Kad CTA, freeze frame ≥ 1.5 s. |

Sebutan: dalam prompt ditulis "Clear Lab" supaya Veo sebut dua perkataan; kapsyen tetap "ClearLab".

---

## Teks setting (sama dalam semua prompt A-roll)

Ikut setting A-roll versi A yang Flow dah buat (ruang tamu, langsir krim) supaya dua video nampak satu siri.

```
SETTING: a Malaysian home living room in the late afternoon, soft warm window light from the side, a beige wall
and cream curtains softly out of focus behind him, a wooden shelf blurred in the background. Shot on a
smartphone front camera held at chest height by the subject (selfie UGC style), vertical 9:16, natural skin
texture, realistic, no filters, no on-screen text, no subtitles, no music.
```

## Watak (sama dalam semua prompt)

```
CHARACTER: a Malaysian Malay man in his mid-30s, short neat black hair, light stubble, warm brown skin, wearing a
plain black crew-neck t-shirt. He talks straight to the camera like he is letting a friend in on a slightly
disgusting secret: wide eyes, a small grimace on the gross parts, casual Malaysian Malay accent, natural pace,
clear diction.
```

## Prompt gambar start-frame

**SF-1: tak pegang produk** (Part 1)
```
Vertical 9:16 photo. [CHARACTER] [SETTING] He faces the camera, framed from mid-chest up, one finger lightly
touching his cheek, eyebrows raised, a slightly disgusted "you won't believe this" face, mouth slightly open as
if about to speak. Photorealistic smartphone photo.
```

**SF-2: pegang produk** (Part 2–4; lampirkan `product_ref.jpg`)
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
ACTION: He touches his cheek, leans toward the camera with wide eyes on "merayap keluar kat kulit korang",
makes a small disgusted shiver, then rubs his fingertips together on "makan minyak kulit" and points at his own
nose pores on "duduk dalam liang roma". Small natural handheld movement. No product in frame.
DIALOGUE (Malay, Malaysian accent, about 10 seconds):
"Tahu tak, malam masa korang tidur, ada hama halus merayap keluar kat kulit korang? Dia makan minyak kulit,
duduk dalam liang roma."
```

**Part 2** (start frame SF-2)
```
[CHARACTER] [SETTING]
ACTION: He holds the yellow pump bottle low at first, nods slowly with a serious face on "hampir semua orang
dewasa ada", makes a grossed-out face on "itu yang hama suka", then lifts the bottle up to chest height, label
to camera, on "Clear Lab Sulfur ni" and holds it still for the last second. The bottle stays exactly as in the
reference image.
DIALOGUE (Malay, Malaysian accent, about 10 seconds):
"Hampir semua orang dewasa ada. Kulit berminyak, peluh tak cuci bersih, itu yang hama suka. Sebab tu ramai
tukar ke Clear Lab Sulfur ni."
```

**Part 3** (start frame SF-2)
```
[CHARACTER] [SETTING]
ACTION: Holding the yellow pump bottle at chest height to one side, label to camera, he raises his free hand and
counts one, two, three fingers on "bersihkan hama, kawal minyak, kurangkan rasa gatal", then mimes pressing the
pump without dispensing on "guna masa mandi" and smiles on "kulit rasa segar". Bottle stays still and
readable, never covers his face.
DIALOGUE (Malay, Malaysian accent, about 10 seconds):
"Sabun sulfur, tiga dalam satu. Bantu bersihkan hama, kawal minyak, kurangkan rasa gatal. Guna masa mandi, buih
lembut, kulit rasa segar."
```

**Part 4** (start frame SF-2)
```
[CHARACTER] [SETTING]
ACTION: Holding the bottle, he raises a cautionary finger on "kulit sensitif, cuba sikit dulu", gives a cheeky
grin and wags his finger on "jangan bagi hama selesa sangat", then points down toward the bottom of the screen
on "tekan beg kuning kat bawah ni" and holds the pointing pose still until the end of the clip.
DIALOGUE (Malay, Malaysian accent, about 9 seconds, then 1 second of silence holding the pose):
"Kulit sensitif, cuba sikit dulu, elak kena mata. Jangan bagi hama selesa sangat kat kulit korang. Tekan beg
kuning kat bawah ni."
```

## Prompt B-roll hama (tiada dialog, 4–8 s, tanpa muzik)

Tambah pada setiap satu: `Vertical 9:16, no on-screen text, no labels, no subtitles, no music, no people's faces
in the microscope shots.`

**BR-H1 hama keluar dari liang roma** (frame 0 / hook, paling geli)
```
Scientific light-microscope footage, extreme magnification, of human facial skin surface: a translucent,
elongated, worm-like Demodex mite with eight tiny stubby legs near its head slowly wriggles out of an oily skin
pore and crawls across the skin ridges, a second one's tail still sticking out of the next pore. Slightly
glossy sebum, shallow depth of field, cool clinical lighting with a faint circular microscope vignette,
documentary realism, slow subtle camera drift.
```

**BR-H2 tidur waktu malam → pipi**
```
Night time in a dark Malaysian bedroom lit by soft blue moonlight through a window: a man in his 30s sleeping
peacefully on his side on a white pillow. The camera slowly and smoothly pushes in toward his cheek until the
skin and its pores fill the frame. Quiet, eerie, cinematic.
```

**BR-H3 folikel penuh hama** (untuk "duduk dalam liang roma")
```
Medical 3D illustration, cross-section of a single human hair follicle in the skin: several translucent
worm-like Demodex mites packed head-down inside the follicle around the hair shaft, their tails sticking out of
the pore opening and twitching slightly, oily sebum glistening. Soft clinical lighting, realistic textures,
slow orbit.
```

**BR-H4 liang roma berminyak makro** (untuk "kulit berminyak")
```
Extreme macro photography of oily human cheek skin: enlarged pores, a thin sheen of oil and tiny beads of
sweat, slow rack focus across the pores. Realistic, slightly unsettling, warm skin tones.
```

**Guna semula dari versi A:** `br_pam`, `br_buih`, `br_bilas`, `br_botol`.

---

## Nota
- Semua shot mikroskop/CGI kena tag "ILUSTRASI" dalam edit, sebab ia bukan rakaman sebenar kulit sesiapa.
- "Hampir semua orang dewasa ada" ikut kajian DNA Demodex (2014). Kalau nak lebih selamat, tukar ke "Kebanyakan
  orang dewasa ada."
- Bunyi: aku boleh synth bunyi "merayap" halus (kresek basah) untuk shot mikroskop dalam `tools/music.py`.
- Hantar 4 A-roll + B-roll hama (mana yang jadi), aku terus edit ke MP4 dalam style PUNCH.
