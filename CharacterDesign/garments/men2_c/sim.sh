#!/bin/zsh
# sim.sh STEP.. : simulation steps for both men at the same time (trousers | shirt)
cd ${0:a:h}; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; for w in david enzo; do ( for s in $@; do $PY $s.py $w; done; [[ $w = david && "$@" = *shirt* ]] && $PY badge.py david ) > /tmp/men2/s_${1}_$w.log 2>&1 & done; wait
