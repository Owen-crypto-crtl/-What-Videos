#!/bin/bash
# render all battery-town shots with camera moves at 15 fps
cd /home/claude/space
DURS=(3.16 4.36 6.08 4.29 4.94 5.19 6.64 3.30 3.73 3.07 5.69 5.59 5.07 4.04)
MOVES=(push pull orbitL push dolly pushfast crane pull dolly orbitR push crane orbitL pull)
for i in $(seq 0 13); do
  s=t$((i+1)); d=$(python3 -c "print(${DURS[$i]}+0.25)")
  if [ -f cam/${s}_done ]; then continue; fi
  python3 anim_cam.py $s $d ${MOVES[$i]} 15 /home/claude/space/cam > /tmp/cam_$s.log 2>&1 && touch cam/${s}_done
  echo "$s $(date +%H:%M)" >> /tmp/cam_progress.txt
done
echo ALLDONE >> /tmp/cam_progress.txt
