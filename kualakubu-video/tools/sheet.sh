#!/bin/bash
# tools/sheet.sh outdir W H t1 t2 ...  : draw film times as stills and join them in a contact sheet
O=$1; W=$2; H=$3; shift 3; mkdir -p "$O"; A=(); for t in "$@"; do A+=("$O/f_$(printf %05.1f "$t").jpg" "film.draw($t)"); done; node "$(dirname "$0")/shot.mjs" "${A[@]}" -- "$W" "$H" 2>&1 | grep -vE "GL Driver|404"
