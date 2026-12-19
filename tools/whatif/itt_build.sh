#!/bin/bash
# In This Town — full build in one go: voice -> render every shot -> compose.
# usage: itt_build.sh <workdir> <shot_module> <out.mp4> [width height spp]
# workdir needs lines.json + cfg.json (+ optional voice.json, pads.json, speeds.json). Resumable: finished shots are skipped.
set -u
WD=$1; MOD=$2; OUT=$3; RW=${4:-540}; RH=${5:-960}; SPP=${6:-5}
HERE=$(cd "$(dirname "$0")" && pwd); cd "$HERE"
LOG=$WD/build.log; echo "START $(date +%H:%M:%S)" >> "$LOG"
[ -f "$WD/plan.json" ] && [ -d "$WD/vo" ] || python3 itt_voice.py "$WD" >> "$LOG" 2>&1 || { echo "VOICE FAILED" >> "$LOG"; exit 1; }
for row in $(python3 -c "import json;[print(f\"{p['shot']}:{p['dur']}\") for p in json.load(open('$WD/plan.json'))]"); do
  k=${row%%:*}; d=$(python3 -c "print(round(${row##*:}+0.3,2))"); need=$(python3 -c "print(int(round($d*24)))")
  have=$(ls "$WD/fr/$k" 2>/dev/null | wc -l)
  if [ "$have" -ge "$need" ]; then continue; fi
  FPS=24 SHOTMOD=$MOD timeout 5400 python3 run_shot.py "$k" "$d" "$WD/fr/$k" "$RW" "$RH" "$SPP" > "$WD/log_$k.txt" 2>&1 || echo "FAIL $k" >> "$LOG"
  echo "$(date +%H:%M:%S) $k $(ls "$WD/fr/$k" 2>/dev/null | wc -l)/$need" >> "$LOG"
done
python3 itt_compose.py "$WD" "$OUT" >> "$LOG" 2>&1 && echo "DONE $(date +%H:%M:%S) $OUT" >> "$LOG" || echo "COMPOSE FAILED" >> "$LOG"
