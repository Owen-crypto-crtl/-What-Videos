#!/bin/bash
# usage: render_wd.sh <workdir> <shotmod>  — renders every plan shot (resumable: DONE markers + skip existing frames)
WD=$1; MOD=$2; cd "$(dirname "$(readlink -f "$0")")"; mkdir -p $WD/fr
python3 -c "import json;[print(p['shot'],p['dur']) for p in json.load(open('$WD/plan.json'))]" | while read SH D; do
  [ -f $WD/fr/$SH/DONE ] && continue
  SHOTMOD=$MOD python3 run_shot.py $SH $D $WD/fr/$SH 540 960 5 > $WD/fr/log_$SH.txt 2>&1 && touch $WD/fr/$SH/DONE
done
echo ALLDONE > $WD/fr/ALLDONE
