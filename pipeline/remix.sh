# bash remix.sh NAME [plan.json]  -> songs/NAME.wav, .mp3, _dry.wav (voice, no echo), _lead.wav. CPU only, about a minute.
set -e; source env.sh; n=${1:?name}; mkdir -p songs
"$PY" build.py "${2:-plan.json}" songs/${n}_raw.wav 0.5 0
"$PY" steady.py songs/${n}_raw.wav songs/${n}_calm.wav "${WOBBLE:-0.2}" "${LOUD:-0.6}"
HALL="${HALL:--18}" SEC="${SEC:-1.7}" CLEAN="${CLEAN:-6}" AIR="${AIR:-0}" "$PY" studio2.py songs/${n}_calm.wav songs/$n.wav
"$PY" export.py songs/$n.wav songs/$n.mp3
