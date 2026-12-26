#!/bin/bash
# tools/multi.sh outdir W H t1 t2 ... : like sheet.sh, but with three browsers at once
O=$1; W=$2; H=$3; shift 3; D="$(dirname "$0")"; N=3; for k in 0 1 2; do L=(); i=0; for t in "$@"; do [ $((i % N)) = $k ] && L+=("$t"); i=$((i+1)); done; [ ${#L[@]} -gt 0 ] && "$D/sheet.sh" "$O" "$W" "$H" "${L[@]}" & done; wait
