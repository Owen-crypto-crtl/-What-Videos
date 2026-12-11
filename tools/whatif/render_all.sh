#!/bin/bash
# Render all Patrick shots at 540x960, 5 spp, 24 fps
cd /home/claude/p2; mkdir -p frames
for k in "$@"; do
  d=$(python3 -c "import json;print(round(json.load(open('plan_durs.json'))['$k']+0.3,2))")
  need=$(python3 -c "print(int(round($d*24)))")
  have=$(ls frames/$k 2>/dev/null | wc -l)
  if [ "$have" -ge "$need" ]; then continue; fi
  rm -rf frames/$k
  FPS=24 timeout 5400 python3 run_shot.py $k $d frames/$k 540 960 5 > logs_$k.txt 2>&1 || echo "FAIL $k" >> render_status.txt
  echo "$(date +%H:%M) $k $(ls frames/$k 2>/dev/null | wc -l)/$need" >> render_status.txt
done
echo "ALLDONE $(date +%H:%M)" >> render_status.txt
