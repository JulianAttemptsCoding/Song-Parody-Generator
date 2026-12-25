# needs WORK (tools folder) and PY (python)
S="${WORK:?}"; export PYTHONUTF8=1 HF_HUB_OFFLINE=1
# args: version name; runs every check on songs/<v>.mp3 in parallel
v=$1; rm -f sq_*.json held_$v.json; A=""; for s in V1 V2 BR1 V3 V4 V5 BR2 V6 OUT; do A="$A $s@songs/$v.mp3"; done
( "${PY:-python}" sep.py "$S" "songs/$v.mp3=stems/$v" >sep_$v.log 2>&1; grep Error sep_$v.log; "${PY:-python}" qa_all.py $v songs/$v.mp3 > qa_$v.txt 2>&1 ) &
( bash scoreall.sh $A 2>&1 | grep Error ) &
( TH=3 "${PY:-python}" strictq.py small held_$v.json $A > held_$v.txt 2>&1 ) &
( "${PY:-python}" tuned.py songs/${v}_dry.wav > tn_$v.txt 2>/dev/null ) &
( "${PY:-python}" noise.py songs/$v.wav | tail -2 > nz_$v.txt; "${PY:-python}" rasp.py songs/${v}_dry.wav | awk '{d+=$4;n++}END{print "flutter",d/n}' >> nz_$v.txt ) &
wait; "${PY:-python}" showq.py $v | cut -c1-1100; cat qa_$v.txt tn_$v.txt nz_$v.txt; date
