#!/usr/bin/env bash
# Start a new MERAH BIRU 3D film as a copy of the reference project, without its topic files (voiceover, renders, scripts, cover).
# usage (repo root): .claude/skills/merah-biru-3d-style/scripts/new_project.sh <topic>-video
set -e
ROOT=$(cd "$(dirname "$0")/../../../.." && pwd); D=${1:?name, e.g. banjir-video}; case $D in /*) ;; *) D="$ROOT/$D";; esac
[ -e "$D" ] && { echo "$D already exists"; exit 1; }
mkdir -p "$D"; cd "$ROOT/ecrl-stesen-video"
tar -cf - --exclude=./renders --exclude=./.hyperframes --exclude=./SCRIPT.md --exclude=./TIKTOK.txt --exclude=./cover.jpg --exclude=./boards/img --exclude=./assets/voiceover.mp3 --exclude='./assets/transcript*.json' --exclude=./assets/sfx.wav . | tar -xf - -C "$D"
mkdir -p "$D/renders"; sed -i "s/ecrl-stesen-video/$(basename "$D")/" "$D/package.json" "$D/tools/build.py" "$D/tools/make_sfx.py"
echo "created $D. Next: assets/voiceover.mp3, transcribe, then CUT/VO_LEN/TOTAL, scenes, FIX and LINES in tools/build.py, the shots in assets/shots.js, camera/pins/lines in assets/world.js"
