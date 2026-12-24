#!/bin/bash
# par.sh <wd> <mod> : render plan shots in reverse order, 3 at a time (itt_build does them forwards)
WD=$1; export SHOTMOD=$2 FPS=24; cd /home/user/-What-Videos/tools/whatif
python3 -c "import json;[print(p['shot'],round(p['dur']+0.3,2)) for p in reversed(json.load(open('$WD/plan.json')))]" | xargs -P 3 -n 2 sh -c 'need=$(python3 -c "print(int(round($1*24)))"); [ $(ls '$WD'/fr/$0 2>/dev/null | wc -l) -ge $need ] || python3 run_shot.py $0 $1 '$WD'/fr/$0 540 960 5 > '$WD'/plog_$0.txt 2>&1'
