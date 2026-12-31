#!/bin/bash
# frames.sh outdir w h t1 t2 ... : film stills, split over 4 browsers; each browser stays at one place
O=$(realpath -m "$1"); W=$2; H=$3; shift 3; mkdir -p "$O"; cd "$(dirname "$0")/.."
node -e 'import("./assets/timing.js").then((m) => { const g = {}; for (const t of process.argv.slice(1)) (g[m.siteAt(+t)] ??= []).push(t); const J = []; for (const [k, v] of Object.entries(g)) for (let i = 0; i < v.length; i += 12) J.push(k + " " + v.slice(i, i + 12).join(" ")); console.log(J.join("\n")); })' "$@" | xargs -d '\n' -P 4 -I{} bash -c 'set -- {}; s=$1; shift; a=(); for t in "$@"; do [ -f "'"$O"'/f_$t.jpg" ] || a+=("'"$O"'/f_$t.jpg" "film.draw($t)"); done; [ ${#a[@]} -gt 0 ] && Q="&site=$s" node tools/shot.mjs "${a[@]}" -- '"$W $H"' 2>&1 | grep -v "ReadPixels\|^load\|calls\|ms {"'
exit 0
