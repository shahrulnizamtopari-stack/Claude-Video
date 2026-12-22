#!/bin/bash
# board.sh <new empty dir> t1 t2 ... -> stills + contact sheet <dir>/sheet.jpg (8 frames, 4x2)
d=${1:?}; shift; NODE_PATH=$(npm root -g) node "$(dirname "$0")/stills.cjs" "$d" "$@" && ffmpeg -loglevel error -y -pattern_type glob -i "$d/*.png" -vf "scale=400:-1,tile=4x2" -frames:v 1 "$d/sheet.jpg"
