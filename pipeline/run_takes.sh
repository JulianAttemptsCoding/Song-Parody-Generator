# usage: run_takes.sh job...   waits for memory, resumes after a low-memory stop
S="${WORK:?set WORK to the folder that holds the tools}"; export PYTHONUTF8=1 HF_HUB_OFFLINE=1
free(){ powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory/1KB)" | tr -d '\r'; }
for try in 1 2 3 4 5 6; do
  for w in $(seq 1 60); do [ "$(free)" -gt 6300 ] && break; sleep 20; done
  f=$(free); [ "$f" -gt 6300 ] || { echo "gave up: only $f MB free"; exit 1; }
  echo "try $try, $f MB free"; "${PY:-python}" ying.py "$S" takes "$@" > ying.log 2>&1; r=$?
  grep -E "^(model|OK|ENCODED|LOWMEM| *late)|Error" ying.log | cut -c1-200; [ $r = 0 ] && exit 0; [ $r = 75 ] || { tail -8 ying.log; exit $r; }
done
