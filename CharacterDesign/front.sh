#!/bin/zsh
# front.sh on|off : put the editor in front (hair with guides shows only then), and give the front place back to the previous app.
S=/tmp/wattleview_front_app
if [ "$1" = on ]; then
  lsappinfo info -only bundlepath $(lsappinfo front) | sed -E 's/.*="(.*)"/\1/' > $S
  open -a "/Users/Shared/Epic Games/UE_5.7/Engine/Binaries/Mac/UnrealEditor.app"; sleep 1.5
else
  P=$(cat $S 2>/dev/null); [ -d "$P" ] && [[ "$P" != *UnrealEditor* ]] && open "$P" || open -a Claude
fi
