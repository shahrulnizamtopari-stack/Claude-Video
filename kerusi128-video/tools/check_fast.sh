#!/usr/bin/env bash
# Full `hyperframes check` on throwaway copies whose WebGL layers render at 12% size (same layout, minutes faster), split in 3 ranges.
# usage: tools/check_fast.sh <workDir>     exit 1 if any part is not ok
set -e
W=${1:?work dir}; T=$(grep -oP 'TOTAL = [\d.]+, \K[\d.]+' tools/build.py); mkdir -p "$W"
R=($(python3 -c "t=$T; print(f'0,{t/3:.2f} {t/3:.2f},{2*t/3:.2f} {2*t/3:.2f},{t}')"))
for i in 0 1 2; do D="$W/part$i"; mkdir -p "$D"; cp -r assets compositions index.html hyperframes.json package.json "$D/"
  sed -i 's/Number(vars.previewScale) || 1/0.12/' "$D/assets/world.js"; grep -q '0.12;' "$D/assets/world.js" || { echo "previewScale hook missing in assets/world.js"; exit 1; }
  (cd "$D"; timeout 600 npx --yes hyperframes@0.9.6 check --json --range "${R[$i]}" --samples 7 > "$W/check$i.json" 2> "$W/check$i.err" || true) & done; wait
python3 - "$W" <<'P'
import json, sys
bad = 0
for i in range(3):
    try: d = json.load(open(f"{sys.argv[1]}/check{i}.json"))
    except Exception as e: print("part", i, "no report:", e); bad = 1; continue
    print("part", i, "ok" if d.get("ok") else "NOT OK"); bad |= not d.get("ok"); seen = set()
    def walk(o):
        if isinstance(o, dict):
            if "severity" in o and "GPU stall" not in str(o.get("message")):
                k = (o["severity"], o.get("code"), str(o.get("selector"))[:60], str(o.get("message"))[:160])
                if k not in seen: seen.add(k); print("  ", *k, o.get("time", ""))
            for v in o.values(): walk(v)
        elif isinstance(o, list): [walk(v) for v in o]
    walk(d)
sys.exit(int(bad))
P
