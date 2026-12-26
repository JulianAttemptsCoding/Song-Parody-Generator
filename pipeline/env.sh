# source env.sh   (from pipeline/, in Git Bash). Uses ../tools or ~/song-parody-tools unless WORK, PY or COVER are already set.
[ -d ../tools ] && T="$PWD/../tools" || T="$HOME/song-parody-tools"
export WORK="${WORK:-$(cygpath -m "$T" 2>/dev/null || echo "$T")}"
export PY="${PY:-$WORK/yv/Scripts/python.exe}" COVER="${COVER:-stems/source_cover.wav}" PYTHONUTF8=1 HF_HUB_OFFLINE=1
