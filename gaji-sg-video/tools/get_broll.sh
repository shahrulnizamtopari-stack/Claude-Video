#!/usr/bin/env bash
# Fetch the B-roll (Mixkit free licence: commercial use OK, no attribution required; https://mixkit.co/license/)
# mp4 is gitignored, so this script is the record. Run from gaji-sg-video/.
set -e
mkdir -p assets/broll
while read -r id name _rest; do
  [ -z "$id" ] || [ "${id:0:1}" = "#" ] && continue
  out="assets/broll/$name.mp4"; [ -s "$out" ] && continue
  for q in 1080 720; do
    if curl -sf -A "Mozilla/5.0" -m 180 -o "$out" "https://assets.mixkit.co/videos/$id/$id-$q.mp4"; then echo "$name <- $id ($q)"; break; fi
  done
done <<'LIST'
# id    name                 scene
30966   sg-marina-night      # 01-03 cutout gambar Singapura
50753   alarm-4am            # 06 jam loceng
42039   car-night-traffic    # 06 dalam kereta, sesak
45260   rain-highway-night   # 05-06 cermin hujan, lebuh raya
28679   sg-highway-night     # 06 lebuh raya Singapura
31416   lights-off-night     # 07 balik malam, tutup lampu
45110   child-asleep         # 07 anak dah tidur
24063   worker-late-night    # 08 penat lewat malam
4701    man-head-down        # 08/12 jiwa kosong
6077    asian-family-tv      # 09 keluarga dekat
20119   kl-night             # 09 Malaysia
18299   empty-wallet         # 10 dompet kosong
46994   calculator-coins     # 10 kira komitmen
23524   budget-split         # 10 asingkan duit
45055   toy-store            # 11 mainan
4569    boy-with-toy         # 11 anak & mainan
47744   light-trails         # peralihan
LIST
