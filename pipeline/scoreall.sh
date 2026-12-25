# score takes with both models at once, two workers each. args: files
S="${WORK:?set WORK to the folder that holds the tools}"; export PYTHONUTF8=1 HF_HUB_OFFLINE=1 TH=3
A=("$@"); H=$(( (${#A[@]}+1)/2 )); T=$(date +%s)
for m in base.en small.en; do "${PY:-python}" strictq.py $m sq_${m}_$T.a.json "${A[@]:0:$H}" & "${PY:-python}" strictq.py $m sq_${m}_$T.b.json "${A[@]:$H}" & done; wait
