#!/usr/bin/env bash
# One-time setup: Blender as a Python module, the MPFB human add-on and the CC0 human assets (about 1.5 GB).
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p assets/packs renders
[ -d venv ] || { python3 -m venv venv; venv/bin/pip install -q bpy==5.3.1 pillow; }
H=c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad
[ -s assets/mpfb.zip ] || curl -fsSL -o assets/mpfb.zip "https://extensions.blender.org/download/sha256:$H/add-on-mpfb-v2.0.18.zip"
echo "$H  assets/mpfb.zip" | sha256sum -c -
[ -s assets/studio.hdr ] || curl -fsSL -o assets/studio.hdr https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/studio_small_09_2k.hdr
for p in makehuman_system_assets skins01; do
  [ -e "assets/.$p" ] && continue
  curl -fsSL -o "assets/$p.zip" "https://files.makehumancommunity.org/asset_packs/$p/${p}_cc0.zip"
  unzip -q -o "assets/$p.zip" -d assets/packs; rm "assets/$p.zip"; touch "assets/.$p"
done
[ -s assets/Montserrat-Bold.ttf ] || { venv/bin/pip install -q fonttools; curl -fsSL -o assets/Montserrat.ttf "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf"; venv/bin/fonttools varLib.instancer assets/Montserrat.ttf wght=700 -o assets/Montserrat-Bold.ttf; }
venv/bin/python fetch_ph.py
BLENDER_USER_RESOURCES=$PWD/assets/buser venv/bin/python man.py; SUIT=male_casualsuit01 MAN=assets/man2.blend BLENDER_USER_RESOURCES=$PWD/assets/buser venv/bin/python man.py
venv/bin/python shirt.py
