#!/bin/sh
# renders 450 frames in 4 workers: tools/render.sh <framedir> [width]
cd "$(dirname "$0")/.."; export NODE_PATH=$(npm root -g); W=${2:-1080}
for r in "0 113" "113 226" "226 338" "338 450"; do node tools/shoot.cjs "$1" $W --range $r & done; wait; ls "$1" | wc -l; echo RENDER_DONE
