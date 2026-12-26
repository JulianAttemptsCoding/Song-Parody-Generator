#!/usr/bin/env bash
# Run from pipeline in Git Bash
set -e
source env.sh
export WOBBLE=0.2 LOUD=0.6 CLEAN=6 AIR=0 HALL=-18 SEC=1.7 LEAD=0
bash remix.sh astra_selected plan_astra.json
"$PY" astra_finish.py final
"$PY" export.py songs/astra_final.wav songs/astra_final.mp3
