#!/bin/zsh
# mem.sh [LIMIT_GB] : memory of the Stage 1 editor. The MetaHuman editor keeps each placed test copy in memory; restart it (save first, quit_editor, start.sh) above the limit.
P=$(pgrep -f "MacOS/UnrealEditor .*WattleviewStage1.uproject"); [ -z "$P" ] && { echo "EDITOR NOT RUNNING"; exit; }
footprint -p $P | grep Footprint | awk -v l=${1:-28} '{g=$5; if($6=="MB")g=g/1024; printf "EDITOR %.0f GB %s\n",g,(g>l?"RESTART NEEDED":"ok")}'
