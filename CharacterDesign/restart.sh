#!/bin/zsh
# restart.sh : clean restart of the Stage 1 editor (frees memory). Refuses when a content package is unsaved. Then builds the studio.
cd /path/to/CharacterDesign; P=$(pgrep -f "MacOS/UnrealEditor .*WattleviewStage1.uproject")
[ -z "$P" ] || { D=$(./ue.sh "print('DIRTY',[str(p.get_name()) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])" | grep DIRTY); echo "$D"
[[ "$D" == *"DIRTY []"* || "$1" == discard ]] || { echo "NOT RESTARTED: save or discard first"; exit 1; }
./ue.sh "unreal.SystemLibrary.quit_editor()" >/dev/null 2>&1
for i in {1..40}; do kill -0 $P 2>/dev/null || break; sleep .5; done
kill -0 $P 2>/dev/null && { echo "STILL OPEN"; exit 1; }; }
L=~/Library/Logs/Unreal\ Engine/WattleviewStage1Editor/WattleviewStage1.log; [ -f $L ] && mv $L ${L%.log}-before-restart.log  # an old log makes start.sh connect too early, and that stops the connector
./start.sh && ./ue.sh "import studio; studio.build(new_level=True)" | grep -iE "rror" | tail -1; ./mem.sh
