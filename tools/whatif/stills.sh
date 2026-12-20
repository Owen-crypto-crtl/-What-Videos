#!/bin/bash
# usage: stills.sh <workdir> <shotmod> <frac>   -> renders one test still per plan shot into <workdir>/test
WD=$1; MOD=$2; FR=${3:-0.6}
cd "$(dirname "$(readlink -f "$0")")"; mkdir -p $WD/test
python3 -c "import json;[print(p['shot'],p['dur']) for p in json.load(open('$WD/plan.json'))]" | \
  xargs -P 2 -n 2 sh -c 'SHOTMOD='$MOD' python3 run_shot.py $0 $1 '$WD'/test 540 960 5 $(python3 -c "print(round($1*'$FR',2))") > '$WD'/test/log_$0.txt 2>&1'
